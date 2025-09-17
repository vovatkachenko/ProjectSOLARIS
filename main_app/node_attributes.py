import random

PLANET_TYPES = [
    "Savanna", "Desert", "Continental", "Tropical",
    "Ocean", "Frozen", "Taiga", "Mountains", "Gas Giant"
]

MEGASTRUCTURES = [
    "Dyson Sphere",
    "RingWorld",
    "Space Fortress"
]

RESOURCES_LIST = [
    "Titanium", "Deuterium", "Water", "Oxygen", "Gold", "Iron", "Copper", "Gems",
    "Lithium", "Platinum", "Tritium", "Helium-3", "Rare Earth Elements", "Silicon Crystals",
    "Uranium", "Hydrogen", "Neutronium", "Antimatter", "Carbon Nanotubes", "Exotic Particles",
    "Organic Compounds", "Cryo Ice"
]

def generate_system_name():
    prefixes = ["Ji", "Ama", "Do", "He", "Ren", "Ul", "Ar", "Ta", "No", "Mi", "Ka", "Sa", "Ra", "Li", "To", "Na", "Ma", "Ka", "Za", "Va", "Xa", "Ya", "La"]
    midnames = ["", "ra", "ri", "ro", "ru", "re", "ri", "ra", "ro", "ru"]
    suffixes = ["ta", "rr", "ix", "ra", "gon", "rex", "la", "nos", "dan", "keth", "lin", "tor", "na", "ra", "ma", "ka", "sa", "ra", "la", "na", "ma", "ka", "sa"]

    if random.random() < 0.6:
        return random.choice(prefixes) + random.choice(suffixes)
    else:
        return random.choice(prefixes) + random.choice(midnames) + random.choice(suffixes)


def generate_node_attributes(name, faction_name="Independent"):
    has_planet = random.random() < 0.2  # 20% of systems have a planet
    has_station = random.random() < 0.5

    moons = 0
    if has_planet:
        moons = random.randint(0, 5)

    planet_type = None
    planet_size = None
    if has_planet:
        planet_type = random.choice(PLANET_TYPES)
        if planet_type == "Gas Giant":
            planet_size = round(random.uniform(4.0, 6.0), 2)
        else:
            planet_size = round(random.uniform(0.5, 2.5), 2)

    if not has_planet and not has_station:
        population = random.randint(1, 100_000)
    else:
        if planet_type == "Gas Giant":
            population = min(random.randint(500_000, 1_000_000), 1_000_000)
        else:
            base_pop = random.randint(1_000_000, 100_000_000)
            if planet_size:
                base_pop = int(base_pop * (planet_size / 1.0))
            population = base_pop + moons * 100_000
            if not has_planet:
                population = random.randint(1_000_000, 5_000_000)

    # Reduce population by 75% for Independent factions
    if ("independent" in faction_name.lower()) or ("независимые" in faction_name.lower()):
        population = int(population * 0.25)

    star_type = "Binary Star" if random.random() < 0.1 else "Single Star"

    # Tech level restriction for independent factions
    if ("independent" in faction_name.lower()) or ("независимые" in faction_name.lower()):
        tech_level = random.choice(["Low", "Medium"])
    else:
        tech_level = random.choice(["Low", "Medium", "High"])

    if tech_level == "Low":
        infrastructure = "Basic"
    elif tech_level == "Medium":
        infrastructure = random.choice(["Basic", "Advanced"])
    else:
        infrastructure = random.choice(["Advanced", "Highly Advanced"])

    # Resources, з новим розширеним списком
    resources = random.sample(
        RESOURCES_LIST,
        k=random.randint(1, 6)
    )

    megastructure = None
    megastructure_chance = 0.01 if ("independent" in faction_name.lower()) or ("независимые" in faction_name.lower()) else 0.1

    if random.random() < megastructure_chance:
        possible_megastructures = MEGASTRUCTURES.copy()
        # RingWorld можна будувати тільки якщо нема заселених планет
        if has_planet and population > 0:
            possible_megastructures = [m for m in possible_megastructures if m != "RingWorld"]
        if possible_megastructures:
            megastructure = random.choice(possible_megastructures)

    if megastructure == "RingWorld":
        population = max(population + 10_000_000, 10_000_000)

    tech_factor = {"Low": 0.5, "Medium": 1.0, "High": 1.5}[tech_level]
    infra_factor = {
        "Basic": 0.5,
        "Advanced": 1.0,
        "Highly Advanced": 1.5
    }[infrastructure]
    resource_factor = 0.1 * len(resources)

    capitalization = population * (tech_factor + infra_factor + resource_factor)

    if megastructure == "Dyson Sphere":
        capitalization *= 2.0
    elif megastructure == "RingWorld":
        capitalization *= 1.8
    elif megastructure == "Space Fortress":
        capitalization *= 1.5

    return {
        "name": name,
        "faction": faction_name,
        "population": population,
        "tech_level": tech_level,
        "infrastructure": infrastructure,
        "has_station": has_station,
        "has_planet": has_planet,
        "moons": moons,
        "resources": resources,
        "star_type": star_type,
        "planet_type": planet_type,
        "planet_size": planet_size,
        "megastructure": megastructure,
        "capitalization": int(capitalization)
    }
