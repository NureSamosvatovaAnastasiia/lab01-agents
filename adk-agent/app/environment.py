"""Середовище агента: перевірені відомості про прийоми рефакторингу.

Детермінований код без LLM.

Джерела фактів:
1. M. Fowler, "Refactoring: Improving the Design of Existing Code",
   2nd ed., Addison-Wesley, 2018: Extract Function (с. 106),
   Inline Function (с. 115), Rename Variable (с. 137),
   Introduce Parameter Object (с. 140), Move Function (с. 198),
   Replace Conditional with Polymorphism (с. 272).
2. Онлайн-каталог https://refactoring.com/catalog/ (назви та синоніми:
   Extract Method = Extract Function, Inline Method = Inline Function,
   Move Method = Move Function).
"""

REFACTORINGS: dict[str, str] = {
    "extract-method": (
        "Extract Method (у 2-му виданні Extract Function): фрагмент коду "
        "виносять в окрему функцію, назва якої пояснює його призначення. "
        "Це відокремлює намір коду від реалізації."
    ),
    "inline-method": (
        "Inline Method (у 2-му виданні Inline Function): виклик функції "
        "замінюють її тілом, а саму функцію видаляють. Застосовують, коли "
        "тіло так само зрозуміле, як назва, або непряма адресація зайва."
    ),
    "move-method": (
        "Move Method (у 2-му виданні Move Function): функцію переносять в "
        "інший контекст (клас чи модуль), з елементами якого вона пов'язана "
        "тісніше. Це покращує модульність."
    ),
    "rename-variable": (
        "Rename Variable: змінній дають назву, яка краще пояснює її "
        "призначення. Якщо змінну широко використовують, її спочатку "
        "інкапсулюють."
    ),
    "replace-conditional-with-polymorphism": (
        "Replace Conditional with Polymorphism: умовну логіку (switch або "
        "if/else за типом) замінюють класами, кожен з яких реалізує свій "
        "варіант поведінки в перевизначеному методі."
    ),
    "introduce-parameter-object": (
        "Introduce Parameter Object: групу параметрів, які постійно "
        "передають разом, замінюють одним об'єктом. Це скорочує список "
        "параметрів і робить зв'язок між даними явним."
    ),
}

ALIASES: dict[str, str] = {
    "extract-function": "extract-method",
    "inline-function": "inline-method",
    "move-function": "move-method",
}

INVERSES: dict[str, str] = {
    "extract-method": "inline-method",
    "inline-method": "extract-method",
}

NOT_FOUND = "NOT_FOUND"


def normalize_name(name: str) -> str:
    """Зводить 'Extract Method', 'extract_method' тощо до ключа 'extract-method'."""
    words = name.lower().replace("_", " ").replace("-", " ").split()
    key = "-".join(words)
    return ALIASES.get(key, key)


def lookup_refactoring(name: str) -> str:
    """Return verified information about one refactoring technique.

    Use it when the user asks about a specific refactoring such as
    extract-method, inline-method, move-method, rename-variable,
    replace-conditional-with-polymorphism or introduce-parameter-object.

    Args:
        name: identifier of the refactoring, for example "extract-method".

    Returns:
        "<id>: <description>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    if key not in REFACTORINGS:
        return f"{NOT_FOUND}: no verified information about '{name}'."
    return f"{key}: {REFACTORINGS[key]}"


def get_inverse_refactoring(name: str) -> str:
    """Return the inverse of one refactoring technique.

    Use it when the user asks which refactoring undoes or reverses another one.

    Args:
        name: identifier of the refactoring, for example "extract-method".

    Returns:
        "inverse of <id>: <inverse id>" or a line starting with NOT_FOUND.
    """
    key = normalize_name(name)
    if key not in REFACTORINGS:
        return f"{NOT_FOUND}: no verified information about '{name}'."
    if key not in INVERSES:
        return f"{NOT_FOUND}: no verified inverse refactoring for '{key}'."
    return f"inverse of {key}: {INVERSES[key]}"
