import random
from typing import TypedDict
from app.schema.room import RoomCategory


class StoryEntry(TypedDict):
    sentence: str


STORIES_BY_CATEGORY: dict[RoomCategory, list[StoryEntry]] = {
    RoomCategory.COMEDY: [
        {"sentence": "A dog steals pizza from a picnic table."},
        {"sentence": "A cat chef flips pancakes onto the floor."},
        {"sentence": "A monkey stacks bananas beside a tiny bank."},
        {"sentence": "A penguin serves soup wearing a tall hat."},
        {"sentence": "A chicken and robot dance under disco lights."},
    ],
    RoomCategory.FANTASY: [
        {"sentence": "A wizard rides a dragon over a castle."},
        {"sentence": "A princess pulls a glowing sword from a stone."},
        {"sentence": "A tiny fairy faces a monster beside a mushroom."},
        {"sentence": "A dragon flies away with a crown in its claws."},
        {"sentence": "A wizard opens a portal as candy spills out."},
    ],
    RoomCategory.FAMILY_FRIENDLY: [
        {"sentence": "A squirrel builds a treehouse with a ladder."},
        {"sentence": "A boy rides a bike as his dog runs beside him."},
        {"sentence": "A teddy bear wears a party hat beside a cake."},
        {"sentence": "A rabbit sells carrots from a wooden stall."},
        {"sentence": "Ducks camp beside a tent under pine trees."},
    ],
    RoomCategory.ADVENTURE: [
        {"sentence": "A pirate opens a treasure chest on the beach."},
        {"sentence": "An explorer rows a boat toward an underwater cave."},
        {"sentence": "A knight stands before a castle with a shield."},
        {"sentence": "A treasure map and key lie on a wooden table."},
        {"sentence": "An adventurer climbs a mountain with a flag and backpack."},
    ],
    RoomCategory.SCI_FI: [
        {"sentence": "An alien eats ice cream beside a flying saucer."},
        {"sentence": "A robot plants a flag on Mars beside a rocket."},
        {"sentence": "A spaceship flies past a ringed planet and stars."},
        {"sentence": "An astronaut waves beside a moon rover and flag."},
        {"sentence": "A time traveler meets a dinosaur beside a glowing clock."},
    ],
    RoomCategory.MYSTERY: [
        {"sentence": "A detective inspects a diamond with a magnifying glass."},
        {"sentence": "A secret note peeks from a book beside a candle."},
        {"sentence": "A thief runs away with the king's shoes."},
        {"sentence": "Footprints cross a room toward a partly open door."},
        {"sentence": "A treasure chest hides behind a portrait on the wall."},
    ],
    RoomCategory.ANIMALS: [
        {"sentence": "A penguin surfs beside a cactus in the desert."},
        {"sentence": "A lion trims a monkey's mane with scissors."},
        {"sentence": "A giraffe squeezes into a tiny treehouse."},
        {"sentence": "Monkeys carry bananas in delivery baskets."},
        {"sentence": "A turtle races a red sports car on a track."},
    ],
    RoomCategory.SCHOOL: [
        {"sentence": "A robot writes on the chalkboard as students watch."},
        {"sentence": "A student leads a dinosaur through the school gates."},
        {"sentence": "A giant pencil stands beside the principal's desk."},
        {"sentence": "Students find a tunnel under the classroom rug."},
        {"sentence": "A teacher vanishes, leaving floating glasses behind."},
    ],
    RoomCategory.OFFICE: [
        {"sentence": "A cat in a tie points at office workers."},
        {"sentence": "A worker mails a giant love letter to the office."},
        {"sentence": "A robot types at a desk beside paper stacks."},
        {"sentence": "Office workers meet around a table underwater."},
        {"sentence": "A goat stands on the conference table among papers."},
    ],
    RoomCategory.RANDOM_CHAOS: [
        {"sentence": "A banana rides a unicycle past grocery shelves."},
        {"sentence": "A giant chicken wears sunglasses on a city street."},
        {"sentence": "A pizza with wings flies past the moon and stars."},
        {"sentence": "A fridge sings on the sidewalk with music notes."},
        {"sentence": "A dinosaur skateboards past traffic cones."},
    ],
}


def pick_story_for_round(category: RoomCategory) -> str:
    """Return one random sentence for the selected category."""
    stories = STORIES_BY_CATEGORY.get(
        category,
        STORIES_BY_CATEGORY[RoomCategory.COMEDY],
    )

    return random.choice(stories)["sentence"]
