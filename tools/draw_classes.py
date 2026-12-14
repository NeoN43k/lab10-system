"""Создаёт две UML-диаграммы классов в SVG. Требуется только Python 3.9+."""

from html import escape
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from models import restored, schema

# Координаты и ширина UML-блоков. Верхняя строка задаёт структуру университета,
# средняя — персонал, нижняя — проекты, участие и учебные курсы.
BOXES = {
    "University": (45, 135, 465),
    "Faculty": (620, 135, 290),
    "Department": (1040, 135, 270),
    "Employee": (620, 380, 290),
    "AdministrativeEmployee": (45, 555, 335),
    "Researcher": (620, 555, 290),
    "Lecturer": (1040, 555, 270),
    "Project": (45, 770, 330),
    "Participation": (620, 770, 290),
    "Course": (1040, 770, 270),
}

# Стрелки направлены от владельца поля к объекту. Наследование направлено
# от подкласса к базовому классу, ромб отмечает сторону целого.
ROUTES = {
    ("University", "faculties"): ((510, 171), (620, 171)),
    ("University", "employees"): ((510, 340), (564, 340), (564, 420), (620, 420)),
    ("University", "projects"): ((410, 381), (410, 721), (117, 721), (117, 770)),
    ("University", "courses"): ((45, 330), (24, 330), (24, 947), (1185, 947), (1185, 921)),
    ("Faculty", "departments"): ((910, 173), (1040, 173)),
    ("Faculty", "dean"): ((764, 286), (764, 380)),
    ("Researcher", "departments"): ((910, 593), (974, 593), (974, 231), (1040, 231)),
    ("Lecturer", "courses"): ((1175, 668), (1175, 770)),
    ("Project", "participations"): ((375, 808), (620, 808)),
    ("Participation", "researcher"): ((765, 770), (765, 687)),
}
INHERITANCE = {
    "AdministrativeEmployee": ((230, 555), (230, 540), (694, 540), (694, 531)),
    "Researcher": ((802, 555), (802, 531)),
    "Lecturer": ((1040, 623), (910, 623)),
}
COMPOSITION = {("University", "faculties"), ("Faculty", "departments"),
               ("Project", "participations")}
AGGREGATION = {("University", "employees"), ("University", "projects"),
               ("University", "courses")}
CARDINALITIES = {
    ("University", "faculties"): ("1", "1..*"),
    ("Faculty", "departments"): ("1", "1..*"),
    ("Faculty", "dean"): ("0..*", "1"),
    ("Researcher", "departments"): ("0..*", "1..*"),
    ("Lecturer", "courses"): ("0..*", "1..*"),
    ("Project", "participations"): ("1", "0..*"),
    ("Participation", "researcher"): ("0..*", "1"),
    ("University", "employees"): ("1", "1..*"),
    ("University", "projects"): ("1", "0..*"),
    ("University", "courses"): ("1", "0..*"),
}


def label(x, y, value, css="", anchor="start"):
    return (f'<text x="{x}" y="{y}" class="{css}" '
            f'text-anchor="{anchor}">{escape(value)}</text>')


def type_name(annotation):
    if annotation.startswith("list["):
        return f"{annotation[5:-1]} [*]"
    return {"str": "String", "int": "Integer", "date": "Date", "None": "Void"}.get(
        annotation, annotation
    )


def draw_box(name, fields, methods):
    x, y, width = BOXES[name]
    height = 54 + 19 * max(1, len(fields)) + 19 * max(1, len(methods)) + 21
    body = [
        f'<rect class="box" x="{x}" y="{y}" width="{width}" height="{height}" rx="6"/>',
        f'<path class="head" d="M{x + 1} {y + 36} V{y + 7} Q{x + 1} {y + 1} {x + 7} {y + 1}'
        f' H{x + width - 7} Q{x + width - 1} {y + 1} {x + width - 1} {y + 7}'
        f' V{y + 36} Z"/>',
        label(x + width / 2, y + 24, name, "name", "middle"),
        f'<path class="separator" d="M{x} {y + 37} h{width}"/>',
    ]
    for index, (field, kind) in enumerate(fields):
        body.append(label(x + 14, y + 57 + 19 * index, f"{field} : {type_name(kind)}", "member"))
    divider = y + 48 + 19 * max(1, len(fields))
    body.append(f'<path class="separator" d="M{x} {divider} h{width}"/>')
    for index, (method, params, result) in enumerate(methods):
        signature = ", ".join(type_name(kind) for _, kind in params)
        body.append(label(x + 14, divider + 21 + 19 * index,
                          f"{method}({signature}) : {type_name(result)}", "member"))
    return body


def connection(points, start="", end=""):
    coordinates = " ".join(f"{x},{y}" for x, y in points)
    return f'<polyline class="edge" points="{coordinates}" {start} {end}/>'


def diagram(classes, project):
    title = "Проектная диаграмма классов" if project else "Диаграмма классов из кода"
    subtitle = (
        "Университетская информационная система · модель предметной области"
        if project else "Университетская информационная система · результат анализа Python-классов"
    )
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="1000" viewBox="0 0 1360 1000" role="img">
<title>{title}</title>
<style>
text {{ font-family: Arial, sans-serif; fill: #182a39; }}
.title {{ font-size: 32px; font-weight: bold; }}
.subtitle {{ font-size: 16px; fill: #465c6a; }}
.name {{ font-size: 16px; font-weight: bold; }}
.member {{ font-size: 13px; }}
.card {{ font-size: 12px; paint-order: stroke; stroke: #f7fafc; stroke-width: 4px; }}
.box {{ fill: #fff; stroke: #284252; stroke-width: 1.5; }}
.head {{ fill: #e1edf2; }}
.edge {{ fill: none; stroke: #284252; stroke-width: 1.4; }}
.separator {{ fill: none; stroke: #77929e; stroke-width: 1; }}
</style>
<defs>
<marker id="inherit" markerWidth="15" markerHeight="14" refX="14" refY="7"
 orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1 L14 7 L1 13 Z" fill="white" stroke="#284252"/></marker>
<marker id="associate" markerWidth="10" markerHeight="10" refX="9" refY="5"
 orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1 L9 5 L1 9" fill="none" stroke="#284252"/></marker>
<marker id="composition" markerWidth="16" markerHeight="12" refX="0" refY="6"
 orient="auto" markerUnits="userSpaceOnUse"><path d="M0 6 L8 1 L16 6 L8 11 Z" fill="#284252"/></marker>
<marker id="aggregate-target" markerWidth="16" markerHeight="12" refX="16" refY="6"
 orient="auto" markerUnits="userSpaceOnUse"><path d="M0 6 L8 1 L16 6 L8 11 Z" fill="white" stroke="#284252"/></marker>
<marker id="aggregation" markerWidth="16" markerHeight="12" refX="0" refY="6"
 orient="auto" markerUnits="userSpaceOnUse"><path d="M0 6 L8 1 L16 6 L8 11 Z" fill="white" stroke="#284252"/></marker>
</defs>
<rect width="1360" height="1000" fill="#f7fafc"/>
<path d="M45 96 H1310" stroke="#bad0d9"/>''', label(45, 53, title, "title"),
             label(45, 81, subtitle, "subtitle")]
    edges, labels = [], []
    for name, parent, fields, _ in classes:
        if parent:
            edges.append(connection(INHERITANCE[name], end='marker-end="url(#inherit)"'))
        for field, kind in fields:
            key = (name, field)
            if key not in ROUTES:
                continue
            points = ROUTES[key]
            start = ""
            end = 'marker-end="url(#associate)"'
            if project and key in COMPOSITION | AGGREGATION:
                marker = "composition" if key in COMPOSITION else "aggregation"
                start = f'marker-start="url(#{marker})"'
                end = ""
            if project and key == ("Researcher", "departments"):
                end = 'marker-end="url(#aggregate-target)"'
            edges.append(connection(points, start, end))
            if project and key in CARDINALITIES:
                first, last = CARDINALITIES[key]
            else:
                first, last = "", "*" if kind.startswith("list[") else "1"
            if first:
                x, y = points[0]
                next_x, next_y = points[1]
                if next_x == x:
                    labels.append(label(x + 8, y + (16 if next_y > y else -8), first, "card"))
                elif next_x < x:
                    labels.append(label(x - 7, y - 8, first, "card", "end"))
                else:
                    labels.append(label(x + 8, y - 8, first, "card"))
            x, y = points[-1]
            offset_x = 8 if points[-2][0] == x else (-12 if points[-2][0] < x else 12)
            offset_y = (17 if points[-2][1] > y else -8)
            labels.append(label(x + offset_x, y + offset_y, last, "card",
                                "end" if offset_x < 0 else "start"))
    parts += edges
    for name, _, fields, methods in classes:
        parts += draw_box(name, fields, methods)
    parts += labels
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    images = ROOT / "images"
    images.mkdir(exist_ok=True)
    for filename, model, designed in (
        ("classes.svg", schema, True), ("reverse-classes.svg", restored, False)
    ):
        (images / filename).write_text(diagram(model.CLASSES, designed), encoding="utf-8")
