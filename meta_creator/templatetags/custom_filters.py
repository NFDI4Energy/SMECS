from django import template
import re
import json

register = template.Library()

#is_dict: This filter checks if the value is a dictionary, uses the built-in 'isinstance' function to check the type of the value.
@register.filter
def is_dict(value):
    return isinstance(value, dict)

#is_list: This filter checks if the value is a list, uses the built-in 'isinstance' function to check the type of the value.
@register.filter(name='list')
def is_list(value):
    return isinstance(value, list)


@register.filter
def as_list(value):
    """Normalize a scalar or null value for a string-tag field."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


@register.filter
def license_names(value):
    """Extract display/edit values from ConnOSS license CreativeWork objects."""
    values = value if isinstance(value, list) else [value]
    names = []
    for item in values:
        if isinstance(item, dict):
            name = item.get("name")
            if name:
                names.append(name)
        elif item:
            names.append(item)
    return names


@register.filter
def connoss_people(metadata):
    """Merge ConnOSS author and contributor values while retaining role flags."""
    if not isinstance(metadata, dict):
        return []
    merged = {}
    for role in ("author", "contributor"):
        people = metadata.get(role) or []
        if not isinstance(people, list):
            people = [people]
        for person in people:
            if not isinstance(person, dict):
                continue
            given_name = _person_name(person.get("givenName"))
            family_name = _person_name(person.get("familyName"))
            person = {**person, "givenName": given_name, "familyName": family_name}
            if given_name or family_name:
                identity = ("name", given_name.casefold(), family_name.casefold())
            else:
                identity = _person_identity(person)

            row = merged.setdefault(
                identity,
                {**person, "author_role": False, "contributor_role": False},
            )
            if row is not person:
                _merge_person_data(row, person)
            row["author_role" if role == "author" else "contributor_role"] = True
    return list(merged.values())


def _person_name(value):
    """Normalize a person name."""
    if isinstance(value, str):
        return value.strip().strip(",; ")
    return ""


def _person_identity(person):
    identifier = person.get("@id")
    if identifier:
        return ("id", str(identifier).strip().casefold())
    email = person.get("email")
    if isinstance(email, list):
        email = email[0] if email else ""
    if email:
        return ("email", str(email).strip().casefold())
    return ("other", str(person.get("url") or "").strip().casefold())


def _merge_person_data(target, source):
    """Keep non-empty person values from duplicate role records."""
    for key, value in source.items():
        if key in {"author_role", "contributor_role"} or value in (None, "", [], {}):
            continue
        current = target.get(key)
        if current in (None, "", [], {}):
            target[key] = value
        elif isinstance(current, dict) and isinstance(value, dict):
            _merge_person_data(current, value)
        elif isinstance(current, list) or isinstance(value, list):
            current_values = current if isinstance(current, list) else [current]
            new_values = value if isinstance(value, list) else [value]
            combined = list(current_values)
            for item in new_values:
                if isinstance(item, dict):
                    match = next(
                        (existing for existing in combined
                         if isinstance(existing, dict) and _person_identity(existing) == _person_identity(item)),
                        None,
                    )
                    if match is not None:
                        _merge_person_data(match, item)
                    else:
                        combined.append(item)
                elif item not in combined:
                    combined.append(item)
            target[key] = combined
        elif current != value:
            target[key] = [current, value]


@register.filter
def person_value(person, path):
    """Return a (possibly nested) value from a person table row."""
    if not isinstance(person, dict):
        return ""
    value = person
    for key in str(path).split("."):
        if not isinstance(value, dict):
            return ""
        value = value.get(key)
    return value if value is not None else ""


@register.filter
def person_tags(value):
    """Normalise scalar/list person values for tag rendering."""
    if value is None or value == "":
        return []
    values = value if isinstance(value, list) else [value]
    result = []
    for item in values:
        if isinstance(item, dict):
            item = item.get("name") or item.get("url") or ""
        if item:
            result.append(item)
    return result


@register.filter
def json_pretty(value):
    """Render structured ConnOSS values without flattening their shape."""
    if value is None:
        return ""
    return json.dumps(value, ensure_ascii=False, indent=2)


@register.filter
def json_compact(value):
    """Serialize a structured single-line field for an HTML input."""
    if value is None:
        return ""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


@register.filter
def is_url(value):
    """Return whether a scalar value is an absolute HTTP(S) URL."""
    return isinstance(value, str) and value.startswith(("https://", "http://"))


@register.filter
def split(value, separator=","):
    return str(value).split(separator)

#Define 'get' to access values in the dictionary
@register.filter
def get(dictionary, key):
    if not isinstance(dictionary, dict):
        return ''
    return dictionary.get(key, '')

# Define a function to change camelcase to nice output
@register.filter
def camel_to_spaces_lower(value):
    return re.sub(r'(?<!^)(?=[A-Z])', ' ', value).title()

#Define function to check if a author with a given email is present
@register.filter
def check_author(dictionary, contributor):
    if not isinstance(contributor, dict):
        return False
    authors = dictionary.get("author")

    return check_for_value(authors, contributor)

def check_for_value(metadata, contributor):
    if not metadata:
        return False
    for value in metadata:
        if isinstance(value, dict) and value.get('email') == contributor.get('email',''):
            return True
        if isinstance(value, dict) and value.get('givenName') == contributor.get('givenName','') and value.get('familyName') == contributor.get('familyName',''):
            return True
    
    return False

#Define function to check if a maintainer with a given email is present
@register.filter
def check_maintainer(dictionary, email):
    maintainers = dictionary.get("maintainer")

    return check_for_value(maintainers, email)

@register.filter
def prepare_array(obj):
    if isinstance(obj, list) and obj and isinstance(obj[0], dict) and obj[0].get("identifier"):
        return json.dumps(obj)
    return json.dumps([])

@register.filter
def prepare_single(obj):
    return json.dumps(obj)

#Define 'get' to access values in the dictionary
@register.filter
def get_array(dictionary, key):
    result = dictionary.get(key, '')
    if isinstance(result, list) and result:
        return result[0]
    return {}

@register.filter
def row_has_values(row, columns):
    """
    Returns True if at least one value in the row for the given columns is not empty.
    Usage: {% if row|row_has_values:columns %} ... {% endif %}
    """
    for col in columns:
        value = row.get(col, "")
        if value not in [None, '', [], {}]:
            return True
    return False

def _persons_are_same(p1, p2):
    """Return True if two person dicts represent the same individual."""
    if not isinstance(p1, dict) or not isinstance(p2, dict):
        return False

    def first_email(e):
        if isinstance(e, list):
            return e[0].strip().lower() if e else ""
        return (e or "").strip().lower()

    e1, e2 = first_email(p1.get("email")), first_email(p2.get("email"))
    if e1 and e2 and e1 == e2:
        return True

    g1 = (p1.get("givenName") or "").strip().lower()
    f1 = (p1.get("familyName") or "").strip().lower()
    g2 = (p2.get("givenName") or "").strip().lower()
    f2 = (p2.get("familyName") or "").strip().lower()
    return bool(g1 or f1) and g1 == g2 and f1 == f2


@register.filter
def check_person_in_list(person_list, person):
    """
    Return True if person (dict) matches any entry in person_list.
    Used in the unique-tab person table to determine role checkbox state.
    """
    if not isinstance(person_list, list) or not isinstance(person, dict):
        return False
    return any(_persons_are_same(person, p) for p in person_list)


@register.filter
def get_rows(value, metadata_dict):
    """
    Return a deduplicated list of all persons from contributor, author, and
    maintainer when the tab contains all three role lists (i.e. RelatedPersons).
    For all other tabs the original value is returned unchanged.

    Used as {{ value|get_rows:metadata_dict }} on the table row iteration so
    that persons who only appear in 'author' or 'maintainer' (e.g. from a CFF
    source) are also shown in the unified person table.
    """
    if not isinstance(metadata_dict, dict):
        return value

    role_keys = {"contributor", "author", "maintainer"}
    if not role_keys.issubset(set(metadata_dict.keys())):
        return value  # Not the person tab — use the field's own list unchanged

    result = []
    for role_key in ("contributor", "author", "maintainer"):
        for person in metadata_dict.get(role_key, []):
            if not isinstance(person, dict):
                continue
            given  = (person.get("givenName")  or "").strip()
            family = (person.get("familyName") or "").strip()
            if not given and not family:
                continue
            if not any(_persons_are_same(person, p) for p in result):
                result.append(person)

    # If nothing found (all lists have only empty placeholders), fall back so
    # the add-row row still renders correctly
    return result if result else value


@register.filter
def all_types_same(type_metadata, metadata_dict):
    """
    Returns True if all type_metadata values for keys in metadata_dict are the same.Only table-type fields
     count, because the unique tab layout merges them into one shared table. Exclude tabs made only of simple
    fields layout.
    """
    if not metadata_dict:
        return True
    collected_types = [type_metadata.get(key) for key in metadata_dict.keys()]
    first_type = collected_types[0]
    is_table_type = first_type == "person_table" or isinstance(first_type, list)
    return is_table_type and all(t == first_type for t in collected_types)