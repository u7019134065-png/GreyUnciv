#!/usr/bin/env python3
"""
Generate full UncivGray mod content:
25 nations, 25 city-states, 15 eras × 30 techs, currencies (cube system), etc.
Run: python3 generate_full_mod.py
"""
import json
import os
import struct
import zlib

MOD = os.path.dirname(os.path.abspath(__file__))
JSONS = os.path.join(MOD, "jsons")
IMAGES = os.path.join(MOD, "Images")

# --- Color palette (25 major nations) ---
NATION_THEMES = [
    ("Red", "Красная Республика", "Crimson Leader", (220, 20, 60), (255, 210, 210)),
    ("Orange", "Оранжевая Федерация", "Amber Lord", (255, 140, 0), (255, 230, 180)),
    ("Yellow", "Жёлтое Королевство", "Golden Sage", (255, 215, 0), (255, 255, 200)),
    ("Lime", "Лаймовая Лига", "Verdant Chief", (50, 205, 50), (210, 255, 210)),
    ("Green", "Зелёный Союз", "Forest Warden", (34, 139, 34), (200, 255, 200)),
    ("Teal", "Бирюзовый Орден", "Tide Keeper", (0, 128, 128), (180, 240, 240)),
    ("Cyan", "Лазурная Империя", "Sky Marshal", (0, 206, 209), (200, 255, 255)),
    ("Blue", "Синяя Держава", "Azure Admiral", (30, 144, 255), (200, 220, 255)),
    ("Navy", "Тёмно-синий Клан", "Deep Captain", (0, 0, 128), (180, 180, 220)),
    ("Indigo", "Индиго Пакт", "Violet Seer", (75, 0, 130), (210, 190, 255)),
    ("Purple", "Пурпурный Дом", "Royal Magister", (128, 0, 128), (230, 200, 255)),
    ("Magenta", "Малиновый Круг", "Rose Praetor", (255, 0, 255), (255, 210, 255)),
    ("Crimson", "Багровый Щит", "Scarlet Knight", (220, 20, 60), (255, 180, 180)),
    ("Maroon", "Бордовый Ансамбль", "Wine Duke", (128, 0, 0), (220, 160, 160)),
    ("Coral", "Коралловый Сад", "Reef Baron", (255, 127, 80), (255, 220, 200)),
    ("Salmon", "Лососёвый Приют", "Pink Herald", (250, 128, 114), (255, 220, 210)),
    ("Gold", "Золотой Ковчег", "Gilded Emperor", (255, 215, 0), (255, 245, 200)),
    ("Silver", "Серебряный Совет", "Argent Regent", (192, 192, 192), (240, 240, 255)),
    ("Bronze", "Бронзовый Город", "Copper Smith", (205, 127, 50), (255, 220, 180)),
    ("Gray", "Серая Республика", "Ash Gray", (128, 128, 128), (220, 220, 220)),
    ("White", "Белый Антенат", "Pale Archon", (245, 245, 245), (255, 255, 255)),
    ("Black", "Чёрный Пакт", "Obsidian Lord", (20, 20, 20), (120, 120, 120)),
    ("Ivory", "Слоновая Династия", "Cream Scribe", (255, 255, 240), (255, 255, 255)),
    ("Azure", "Лазурный Шпиль", "Cerulean Pilot", (0, 127, 255), (200, 230, 255)),
    ("Violet", "Фиолетовая Тень", "Ultraviolet Sage", (148, 0, 211), (230, 200, 255)),
]

# 25 city-state pairs: Dark/Light + color
CS_BASE_COLORS = [
    "Red", "Orange", "Yellow", "Green", "Cyan", "Blue", "Indigo", "Violet",
    "Magenta", "Crimson", "Teal", "Navy", "Coral", "Gold", "Silver",
    "Gray", "Black", "White", "Azure", "Lime", "Maroon", "Bronze", "Salmon", "Ivory", "Purple",
]

ERA_NAMES = [
    "Древний Красный", "Древний Оранжевый", "Древний Жёлтый", "Древний Зелёный",
    "Древний Синий", "Древний Индиго", "Древний Фиолетовый", "Классический Алый",
    "Классический Лазурный", "Средневековый Багровый", "Ренессансный Бирюзовый",
    "Индустриальный Серый", "Современный Золотой", "Будущий Серебряный", "Сингулярный Цвет",
]

TECHS_PER_ERA = 30
COLS_PER_ERA = 6
ROWS_PER_COL = 5  # 6*5=30

CUBE_YELLOW = "Жёлтый куб"
CUBE_BLUE = "Синий куб"
CUBE_RED = "Красный куб"
SEP_SKILL = "Разделительное умение"


def write_json(name: str, data) -> None:
    path = os.path.join(JSONS, name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
        f.write("\n")
    print(f"  wrote {name}")


def write_png(path: str, width: int, height: int, r: int, g: int, b: int, a: int = 255) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    row = bytes([r, g, b, a] * width)
    raw = b"".join(b"\x00" + row for _ in range(height))
    compressed = zlib.compress(raw, 9)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(
            ">I", zlib.crc32(tag + data) & 0xFFFFFFFF
        )

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", compressed)
        + chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)


def nation_icon(path: str, outer, inner) -> None:
    size = 100
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pixels = []
    cx, cy = size / 2, size / 2
    r_outer, r_inner = size / 2 - 2, size / 2 - 18
    for y in range(size):
        row = b"\x00"
        for x in range(size):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d <= r_inner:
                row += bytes(inner + (255,))
            elif d <= r_outer:
                row += bytes(outer + (255,))
            else:
                row += b"\x00\x00\x00\x00"
        pixels.append(row)
    raw = b"".join(pixels)
    compressed = zlib.compress(raw, 9)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(
            ">I", zlib.crc32(tag + data) & 0xFFFFFFFF
        )

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", compressed)
        + chunk(b"IEND", b"")
    )
    with open(path, "wb") as f:
        f.write(png)


def gen_mod_options():
    write_json(
        "ModOptions.json",
        {"isBaseRuleset": True, "author": "UncivGray"},
    )


def gen_eras():
    eras = []
    for i, name in enumerate(ERA_NAMES):
        pct = int(i * 100 / max(len(ERA_NAMES) - 1, 1))
        eras.append(
            {
                "name": name,
                "researchAgreementCost": 100 + i * 50,
                "startingSettlerCount": 1,
                "startingSettlerUnit": "Поселенец",
                "startingWorkerCount": 1,
                "startingWorkerUnit": "Рабочий",
                "startingMilitaryUnitCount": 2,
                "startingMilitaryUnit": "Воин",
                "startingGold": 50 + i * 10,
                "startingCulture": 10 + i * 2,
                "settlerPopulation": 1,
                "settlerBuildings": [],
                "baseUnitBuyCost": 100 + i * 20,
                "embarkDefense": 3,
                "startPercent": pct,
                "citySound": "cityAncient",
                "iconRGB": [128 + i * 8 % 127, 128, 128 + i * 5 % 127],
            }
        )
    write_json("Eras.json", eras)


def tech_name(era_name: str, col_off: int, row: int) -> str:
    if era_name == ERA_NAMES[7] and col_off == 0 and row == 1:
        return SEP_SKILL
    return f"{era_name} — Знание {col_off * ROWS_PER_COL + row}"


def gen_techs():
    columns = []
    tech_index = 0
    for era_i, era_name in enumerate(ERA_NAMES):
        base_col = era_i * COLS_PER_ERA
        for col_off in range(COLS_PER_ERA):
            col_num = base_col + col_off
            techs_in_col = []
            for row in range(1, ROWS_PER_COL + 1):
                tech_index += 1
                tname = tech_name(era_name, col_off, row)
                prereqs = []
                if row > 1:
                    prereqs.append(tech_name(era_name, col_off, row - 1))
                elif col_off > 0:
                    prereqs.append(tech_name(era_name, col_off - 1, ROWS_PER_COL))
                elif era_i > 0:
                    prev_era = ERA_NAMES[era_i - 1]
                    prereqs.append(tech_name(prev_era, COLS_PER_ERA - 1, ROWS_PER_COL))
                entry = {
                    "name": tname,
                    "row": row,
                    "cost": 10 + tech_index * 3,
                }
                if prereqs:
                    entry["prerequisites"] = prereqs
                if tname == SEP_SKILL:
                    entry["uniques"] = [
                        f"Provides [5] [{CUBE_YELLOW}]",
                        f"Provides [3] [{CUBE_BLUE}]",
                        f"Provides [1] [{CUBE_RED}]",
                    ]
                    entry["quote"] = (
                        "Разделительное умение: 1 красный = 30 синих = 70 жёлтых. "
                        "Каждый ход: 5 жёлтых, 3 синих, 1 красный."
                    )
                techs_in_col.append(entry)
            columns.append(
                {
                    "columnNumber": col_num,
                    "era": era_name,
                    "techCost": 15 + era_i * 10,
                    "buildingCost": 40 + era_i * 15,
                    "wonderCost": 100 + era_i * 50,
                    "techs": techs_in_col,
                }
            )
    write_json("Techs.json", columns)


def gen_shared_buildings():
    """50 buildings distributed across eras."""
    buildings = []
    for i in range(50):
        era = ERA_NAMES[i % len(ERA_NAMES)]
        bname = f"Здание эры {era} #{i + 1}"
        tech = f"{era} — Знание {1 + (i % TECHS_PER_ERA)}"
        entry = {
            "name": bname,
            "cost": 30 + i * 5,
            "maintenance": i % 3,
            "requiredTech": tech,
        }
        stat = i % 5
        if stat == 0:
            entry["culture"] = 1
        elif stat == 1:
            entry["science"] = 1
        elif stat == 2:
            entry["production"] = 1
        elif stat == 3:
            entry["gold"] = 1
        else:
            entry["faith"] = 1
        if i % 10 == 0:
            entry["uniques"] = ["[+1 Happiness] [in this city]"]
        buildings.append(entry)
    # Cube exchange monument (flavor for rates)
    buildings.append(
        {
            "name": "Кубический обменник",
            "cost": 80,
            "requiredTech": SEP_SKILL,
            "culture": 2,
            "isNationalWonder": True,
            "quote": "1 красный куб = 30 синих = 70 жёлтых. Обмен вручную между ресурсами.",
            "uniques": [
                f"Provides [1] [{CUBE_RED}]",
                f"Provides [2] [{CUBE_BLUE}]",
                f"Provides [3] [{CUBE_YELLOW}]",
            ],
        }
    )
    write_json("Buildings.json", buildings)


def gen_nation_unique_buildings():
    """15 unique buildings per nation appended to shared list - write separate merge."""
    extra = []
    for key, ru_name, _, outer, inner in NATION_THEMES:
        for j in range(15):
            era = ERA_NAMES[j % len(ERA_NAMES)]
            extra.append(
                {
                    "name": f"{key} Monument {j + 1}",
                    "uniqueTo": ru_name,
                    "cost": 40 + j * 8,
                    "requiredTech": f"{era} — Знание {1 + j % 10}",
                    "culture": 1 + j % 3,
                    "uniques": [f"[+{1 + j % 2}] Happiness [in this city]"],
                }
            )
    # merge into Buildings.json
    path = os.path.join(JSONS, "Buildings.json")
    with open(path, encoding="utf-8") as f:
        base = json.load(f)
    base.extend(extra)
    write_json("Buildings.json", base)


def gen_base_units():
    units = [
        {
            "name": "Поселенец",
            "unitType": "Civilian",
            "movement": 2,
            "cost": 20,
            "uniques": [
                "Founds a new city <by consuming this unit>",
                "Requires at least [2] population",
            ],
        },
        {
            "name": "Рабочий",
            "unitType": "Civilian",
            "movement": 2,
            "cost": 15,
            "uniques": ["Can build [Farm] improvements on tiles", "Can build [Road] improvements on tiles"],
        },
        {
            "name": "Воин",
            "unitType": "Melee",
            "movement": 2,
            "strength": 8,
            "cost": 20,
        },
    ]
    write_json("Units.json", units)


def gen_nation_units():
    path = os.path.join(JSONS, "Units.json")
    with open(path, encoding="utf-8") as f:
        units = json.load(f)

    unit_types = ["Melee", "Ranged", "Scout", "Siege", "Civilian"]
    for key, ru_name, _, _, _ in NATION_THEMES:
        for j in range(30):
            ut = unit_types[j % len(unit_types)]
            u = {
                "name": f"{key} Unit {j + 1}",
                "uniqueTo": ru_name,
                "unitType": ut if ut != "Civilian" else "Melee",
                "movement": 2 + j % 3,
                "cost": 15 + j * 4,
            }
            if ut != "Civilian":
                u["strength"] = 6 + j % 12
            if ut == "Ranged":
                u["rangedStrength"] = 5 + j % 10
                u["range"] = 2
            if j == 0 and ut == "Melee":
                u["replaces"] = "Воин"
            units.append(u)
    write_json("Units.json", units)


def gen_nations():
    nations = []
    for key, ru_name, leader, outer, inner in NATION_THEMES:
        nations.append(
            {
                "name": ru_name,
                "leaderName": leader,
                "personality": "Gray",
                "preferredVictoryType": "Domination",
                "favoredReligion": f"Религия {key}",
                "startIntroPart1": f"{ru_name} — цвет {key}.",
                "startIntroPart2": "Сила через оттенок.",
                "declaringWar": "Наш цвет не прощает слабости.",
                "attacked": "Мы ответим оттенком стали.",
                "defeated": "Цвет угас, но не забыт.",
                "introduction": f"Добро пожаловать в {ru_name}.",
                "tradeRequest": "Предложение в наших цветах.",
                "outerColor": list(outer),
                "innerColor": list(inner),
                "uniqueName": f"Дар {key}",
                "uniqueText": f"[+1 Production] [in all cities]",
                "uniques": ["[+1 Production] [in all cities]"],
                "cities": [f"Город-{key}", f"Тёмный-{key}", f"Светлый-{key}"],
            }
        )

    # 25 city-states (Dark/Light)
    for i, color in enumerate(CS_BASE_COLORS):
        variant = "Тёмный" if i % 2 == 0 else "Светлый"
        cs_name = f"{variant}-{color}"
        outer = (80, 80, 80) if "Тёмный" in variant else (200, 200, 200)
        inner = (40, 40, 40) if "Тёмный" in variant else (255, 255, 255)
        nations.append(
            {
                "name": cs_name,
                "cityStateType": cs_name,
                "outerColor": list(outer),
                "innerColor": list(inner),
                "cities": [f"{cs_name}-град"],
            }
        )

    nations.append({"name": "Barbarians", "outerColor": [120, 0, 0], "innerColor": [0, 0, 0]})
    nations.append({"name": "Spectator", "outerColor": [128, 128, 128], "innerColor": [255, 255, 255]})
    write_json("Nations.json", nations)


def gen_city_state_types():
    types = []
    for i, color in enumerate(CS_BASE_COLORS):
        variant = "Тёмный" if i % 2 == 0 else "Светлый"
        name = f"{variant}-{color}"
        types.append(
            {
                "name": name,
                "friendBonusUniques": ["Resting point for Influence with City-States is increased by [10]"],
                "allyBonusUniques": ["[+15]% Strength <vs [City-States]>"],
                "color": [128, 128, 128],
            }
        )
    write_json("CityStateTypes.json", types)


def gen_tile_resources():
    resources = []
    stockpiled_uniques = [
        "Stockpiled",
        "Doesn't generate naturally",
        "Excluded from map editor",
        "Cannot be traded",
    ]
    for cube, val in [(CUBE_YELLOW, "низкая"), (CUBE_BLUE, "средняя"), (CUBE_RED, "высокая")]:
        resources.append(
            {
                "name": cube,
                "resourceType": "Strategic",
                "uniques": stockpiled_uniques,
                "civilopediaText": [{"text": f"Кубическая валюта ({val} ценность)."}],
            }
        )
    # 22 more color-themed map resources to reach 25+
    for key, _, _, outer, _ in NATION_THEMES[:22]:
        resources.append(
            {
                "name": f"Руда {key}",
                "resourceType": "Strategic",
                "terrainsCanBeFoundOn": ["Grassland"],
                "production": 1,
                "improvement": "Farm",
                "revealedBy": f"{ERA_NAMES[0]} — Знание 1",
            }
        )
    write_json("TileResources.json", resources)


def gen_beliefs():
    types = ["Pantheon", "Founder", "Follower", "Enhancer", "Pantheon"]
    beliefs = []
    for i in range(25):
        beliefs.append(
            {
                "name": f"Верование {i + 1}",
                "type": types[i % len(types)],
                "uniques": ["[+1 Faith] [in capital]"],
            }
        )
    write_json("Beliefs.json", beliefs)


def gen_religions():
    write_json("Religions.json", [f"Религия {key}" for key, _, _, _, _ in NATION_THEMES])


def gen_policies():
    branches = []
    for i in range(5):
        era = ERA_NAMES[i * 3 % len(ERA_NAMES)]
        branch_name = f"Ветка Цвета {i + 1}"
        members = []
        for m in range(5):
            members.append(
                {
                    "name": f"Политика {i + 1}-{m + 1}",
                    "row": 1 + m % 3,
                    "column": 1 + m % 4,
                    "uniques": [f"[+{m + 1}] Culture [in all cities]"],
                }
            )
        members.append(
            {
                "name": f"{branch_name} Complete",
                "uniques": ["[+1 Happiness] [in all cities]"],
            }
        )
        branches.append(
            {
                "name": branch_name,
                "era": era,
                "uniques": ["[+1 Culture] [in all cities]"],
                "policies": members,
            }
        )
    write_json("Policies.json", branches)


def gen_speeds():
    speeds = [
        {"name": "Очень быстрая", "modifier": 0.5, "turns": [{"yearsPerTurn": 30, "untilTurn": 500}]},
        {"name": "Быстрая", "modifier": 0.75, "turns": [{"yearsPerTurn": 40, "untilTurn": 500}]},
        {"name": "Обычная", "modifier": 1.0, "turns": [{"yearsPerTurn": 60, "untilTurn": 80}, {"yearsPerTurn": 40, "untilTurn": 500}]},
        {"name": "Медленная", "modifier": 1.5, "turns": [{"yearsPerTurn": 80, "untilTurn": 500}]},
        {"name": "Очень медленная", "modifier": 2.0, "turns": [{"yearsPerTurn": 100, "untilTurn": 500}]},
        {"name": "Марафон", "modifier": 3.0, "turns": [{"yearsPerTurn": 150, "untilTurn": 500}]},
    ]
    write_json("Speeds.json", speeds)


def gen_difficulties():
    diffs = []
    for i in range(25):
        diffs.append(
            {
                "name": f"Сложность {i + 1}",
                "baseHappiness": 8 + i,
                "researchCostModifier": 0.8 + i * 0.05,
                "unitCostModifier": 0.9 + i * 0.04,
                "buildingCostModifier": 0.9 + i * 0.04,
                "policyCostModifier": 0.9 + i * 0.04,
                "unhappinessModifier": 0.7 + i * 0.03,
                "barbarianSpawnDelay": max(1, 20 - i),
                "playerBonusStartingUnits": [],
                "turnBarbariansCanEnterPlayerTiles": 10 + i * 2,
                "clearBarbarianCampReward": 20 + i * 2,
            }
        )
    write_json("Difficulties.json", diffs)


def gen_victory_types():
    vtypes = [
        {
            "name": "Domination",
            "victoryScreenHeader": "Capture all capitals!",
            "milestones": ["Capture all capitals"],
            "victoryString": "Победа!",
            "defeatString": "Поражение.",
        }
    ]
    for key, ru_name, _, _, _ in NATION_THEMES[:24]:
        vtypes.append(
            {
                "name": f"Victory-{key}",
                "victoryScreenHeader": f"Победа цвета {key}",
                "milestones": ["Capture all capitals"],
                "victoryString": f"{ru_name} торжествует!",
                "defeatString": f"Цвет {key} угас.",
            }
        )
    write_json("VictoryTypes.json", vtypes)


def gen_specialists():
    specs = []
    for i in range(25):
        specs.append(
            {
                "name": f"Специалист {i + 1}",
                "science": i % 3,
                "culture": (i + 1) % 3,
                "production": (i + 2) % 3,
                "color": [100 + i * 5, 100 + i * 3, 100 + i * 2],
            }
        )
    write_json("Specialists.json", specs)


def gen_promotions():
    promos = []
    for i in range(25):
        promos.append(
            {
                "name": f"Промоушен {i + 1}",
                "uniques": [f"[+{5 + i}%] Strength"],
            }
        )
    write_json("UnitPromotions.json", promos)


def gen_personalities():
    pers = []
    for i in range(25):
        pers.append(
            {
                "name": f"Личность {i + 1}",
                "preferredVictoryType": "Domination",
                "Military": 3 + i % 8,
                "Aggressive": 3 + (i + 2) % 8,
                "War": 2 + (i + 1) % 6,
                "Commerce": 3 + (i + 3) % 8,
                "Diplomacy": 3 + (i + 4) % 8,
            }
        )
    pers.append(
        {
            "name": "Gray",
            "preferredVictoryType": "Domination",
            "Military": 5,
            "Aggressive": 5,
            "War": 3,
            "Commerce": 5,
            "Diplomacy": 5,
        }
    )
    write_json("Personalities.json", pers)


def gen_quests():
    quests = []
    for i in range(25):
        quests.append(
            {
                "name": "Give Gold",
                "description": f"Квест города-государства #{i + 1}: пожертвовать золото.",
                "type": "Individual",
                "influence": 15 + i,
            }
        )
    write_json("Quests.json", quests)


def gen_ruins():
    ruins = []
    stats = ["Science", "Culture", "Gold", "Faith", "Production"]
    for i in range(25):
        stat = stats[i % len(stats)]
        ruins.append(
            {
                "name": f"ruin_{i + 1}",
                "notification": f"Руины дали {stat}!",
                "uniques": [f"Gain [{10 + i}] [{stat}]"],
            }
        )
    write_json("Ruins.json", ruins)


def gen_unit_types():
    write_json(
        "UnitTypes.json",
        [
            {"name": "Civilian", "movementType": "Land"},
            {"name": "Melee", "movementType": "Land"},
            {"name": "Ranged", "movementType": "Land"},
            {"name": "Scout", "movementType": "Land"},
            {"name": "Siege", "movementType": "Land"},
        ],
    )


def gen_terrains():
    terrains = [
        {
            "name": "Grassland",
            "type": "Land",
            "food": 2,
            "movementCost": 1,
            "RGB": [128, 128, 128],
        },
        {
            "name": "Ocean",
            "type": "Water",
            "movementCost": 1,
            "RGB": [64, 64, 96],
        },
        {
            "name": "River",
            "type": "TerrainFeature",
            "occursOn": ["Grassland"],
            "food": 1,
            "RGB": [96, 96, 128],
            "uniques": ["Provides a fresh water source from adjacent tiles"],
        },
    ]
    for i, (key, _, _, outer, _) in enumerate(NATION_THEMES[:22]):
        terrains.append(
            {
                "name": f"Земля {key}",
                "type": "Land",
                "food": 1,
                "production": i % 2,
                "movementCost": 1,
                "RGB": list(outer),
            }
        )
    write_json("Terrains.json", terrains)


def gen_tile_improvements():
    write_json(
        "TileImprovements.json",
        [
            {
                "name": "Farm",
                "terrainsCanBeBuiltOn": ["Grassland"],
                "food": 1,
                "turnsToBuild": 3,
            },
            {
                "name": "Road",
                "terrainsCanBeBuiltOn": ["Land"],
                "turnsToBuild": 2,
                "uniques": ["Can be built outside your borders"],
            },
            {
                "name": "City center",
                "terrainsCanBeBuiltOn": ["Land"],
                "turnsToBuild": -1,
                "uniques": [
                    "Ensures a minimum tile yield of [+2 Food, +1 Production]",
                    "Unpillagable",
                    "Irremovable",
                    "Unbuildable",
                ],
            },
            {
                "name": "Ancient ruins",
                "terrainsCanBeBuiltOn": ["Land"],
                "uniques": [
                    "Unpillagable",
                    "Provides a random bonus when entered",
                    "Unbuildable",
                ],
            },
            {
                "name": "City ruins",
                "terrainsCanBeBuiltOn": ["Land"],
                "uniques": ["Unpillagable", "Unbuildable"],
            },
            {
                "name": "Barbarian encampment",
                "terrainsCanBeBuiltOn": ["Land"],
                "uniques": ["Unpillagable", "Unbuildable"],
            },
        ],
    )


def gen_global_uniques():
    write_json("GlobalUniques.json", {})


def gen_images():
    print("Generating nation icons...")
    for key, ru_name, _, outer, inner in NATION_THEMES:
        nation_icon(
            os.path.join(IMAGES, "NationIcons", f"{ru_name}.png"),
            outer,
            inner,
        )
    for i, color in enumerate(CS_BASE_COLORS):
        variant = "Тёмный" if i % 2 == 0 else "Светлый"
        cs_name = f"{variant}-{color}"
        outer = (80, 80, 80) if "Тёмный" in variant else (200, 200, 200)
        inner = (40, 40, 40) if "Тёмный" in variant else (255, 255, 255)
        nation_icon(os.path.join(IMAGES, "NationIcons", f"{cs_name}.png"), outer, inner)

    # Cube resource icons
    write_png(os.path.join(IMAGES, "ResourceIcons", f"{CUBE_RED}.png"), 64, 64, 220, 20, 60)
    write_png(os.path.join(IMAGES, "ResourceIcons", f"{CUBE_BLUE}.png"), 64, 64, 30, 144, 255)
    write_png(os.path.join(IMAGES, "ResourceIcons", f"{CUBE_YELLOW}.png"), 64, 64, 255, 215, 0)

    # Base unit icons
    write_png(os.path.join(IMAGES, "UnitIcons", "Поселенец.png"), 128, 128, 140, 140, 140)
    write_png(os.path.join(IMAGES, "UnitIcons", "Рабочий.png"), 128, 128, 120, 120, 120)
    write_png(os.path.join(IMAGES, "UnitIcons", "Воин.png"), 128, 128, 100, 100, 100)
    print("  icons done")


def main():
    os.makedirs(JSONS, exist_ok=True)
    print("UncivGray full mod generator")
    gen_mod_options()
    gen_eras()
    gen_techs()
    gen_shared_buildings()
    gen_nation_unique_buildings()
    gen_base_units()
    gen_nation_units()
    gen_nations()
    gen_city_state_types()
    gen_tile_resources()
    gen_beliefs()
    gen_religions()
    gen_policies()
    gen_speeds()
    gen_difficulties()
    gen_victory_types()
    gen_specialists()
    gen_promotions()
    gen_personalities()
    gen_quests()
    gen_ruins()
    gen_unit_types()
    gen_terrains()
    gen_tile_improvements()
    gen_global_uniques()
    gen_images()

    # stats
    counts = {}
    for fn in os.listdir(JSONS):
        if fn.endswith(".json"):
            with open(os.path.join(JSONS, fn), encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                counts[fn] = len(data)
            else:
                counts[fn] = 1
    print("\nGenerated counts:")
    for k, v in sorted(counts.items()):
        print(f"  {k}: {v}")
    with open(os.path.join(JSONS, "Units.json"), encoding="utf-8") as f:
        print(f"  Units total: {len(json.load(f))}")
    with open(os.path.join(JSONS, "Buildings.json"), encoding="utf-8") as f:
        print(f"  Buildings total: {len(json.load(f))}")
    with open(os.path.join(JSONS, "Techs.json"), encoding="utf-8") as f:
        cols = json.load(f)
        print(f"  Tech columns: {len(cols)}, techs: {sum(len(c['techs']) for c in cols)}")


if __name__ == "__main__":
    main()
