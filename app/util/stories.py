import random
from typing import TypedDict
from app.schema.room import RoomCategory


class StoryEntry(TypedDict):
    sentence: str
    splits: dict[int, list[str]]


STORIES_BY_CATEGORY: dict[RoomCategory, list[StoryEntry]] = {
    RoomCategory.COMEDY: [
        {
            "sentence": "A dog stole a pizza from a kingdom.",
            "splits": {
                1: ["A dog stole a pizza from a kingdom."],
                2: [
                    "A dog sneaks into a castle",
                    "The dog runs away with a royal pizza",
                ],
                3: [
                    "A dog sneaks into a castle",
                    "The dog grabs a hot pizza",
                    "Royal guards chase the dog out",
                ],
                4: [
                    "A dog sneaks past castle gates",
                    "A royal chef pulls a hot pizza from the oven",
                    "The dog snatches the pizza off the table",
                    "Angry royal guards chase the dog away",
                ],
                5: [
                    "A sneaky dog peeks through castle gates",
                    "A royal chef sets a fresh pizza on a table",
                    "The dog grabs the whole pizza in its mouth",
                    "The king points in shock at the empty plate",
                    "Royal guards chase the dog down the road",
                ],
            },
        },
    ],
    RoomCategory.FANTASY: [
        {
            "sentence": "A wizard accidentally turned his dragon into a giant frog.",
            "splits": {
                1: ["A wizard accidentally turned his dragon into a giant frog."],
                2: [
                    "A wizard casts a spell at a dragon",
                    "The dragon turns into a giant frog",
                ],
                3: [
                    "A wizard waves a glowing wand at a dragon",
                    "A big smoke cloud covers the dragon",
                    "A giant frog with tiny wings sits there",
                ],
                4: [
                    "A wizard reads from an open spellbook",
                    "Sparks fly from the wand toward a dragon",
                    "A purple smoke cloud surrounds the dragon",
                    "A giant green frog with dragon wings croaks",
                ],
                5: [
                    "A friendly dragon sits beside a wizard",
                    "The wizard trips while waving a glowing wand",
                    "A crooked magic beam hits the dragon",
                    "Poof! A giant smoke cloud hides everything",
                    "A giant frog wearing a dragon collar hops away",
                ],
            },
        },
    ],
    RoomCategory.FAMILY_FRIENDLY: [
        {
            "sentence": "A squirrel built a treehouse out of pancakes.",
            "splits": {
                1: ["A squirrel built a treehouse out of pancakes."],
                2: [
                    "A squirrel carries a stack of pancakes up a tree",
                    "A cozy treehouse made of pancakes and syrup",
                ],
                3: [
                    "A squirrel in a hard hat cooks pancakes",
                    "The squirrel stacks pancakes on a tree branch",
                    "Birds visit the finished pancake treehouse",
                ],
                4: [
                    "A squirrel flips pancakes on a tiny pan",
                    "The squirrel carries pancakes up a ladder",
                    "Pancakes form walls and a butter pat roof",
                    "Maple syrup drips down the finished treehouse",
                ],
                5: [
                    "A squirrel wears a hard hat and apron",
                    "A tall stack of fluffy pancakes sits on a plate",
                    "The squirrel nails pancakes onto a tree branch",
                    "A pat of butter sits on top as a roof",
                    "Squirrel and birds eat syrup from the treehouse",
                ],
            },
        },
    ],
    RoomCategory.ADVENTURE: [
        {
            "sentence": "A pirate found a treasure chest full of rubber ducks.",
            "splits": {
                1: ["A pirate found a treasure chest full of rubber ducks."],
                2: [
                    "A pirate follows a map to a buried chest",
                    "The open chest is overflowing with rubber ducks",
                ],
                3: [
                    "A pirate digs up a chest on an island",
                    "The pirate pries open the treasure chest",
                    "Yellow rubber ducks pop out instead of gold",
                ],
                4: [
                    "A pirate reads a torn treasure map",
                    "The pirate digs a deep hole in the sand",
                    "A heavy wooden chest is pulled out",
                    "Dozens of yellow rubber ducks spill everywhere",
                ],
                5: [
                    "A pirate ship anchors near a palm-tree island",
                    "A pirate follows dotted lines on a treasure map",
                    "The pirate digs up a locked wooden chest",
                    "The pirate smashes the lock with a shovel",
                    "Squeaky yellow rubber ducks bounce out of the chest",
                ],
            },
        },
    ],
    RoomCategory.SCI_FI: [
        {
            "sentence": "An alien landed on Earth just to buy ice cream.",
            "splits": {
                1: ["An alien landed on Earth just to buy ice cream."],
                2: [
                    "A UFO lands next to an ice cream truck",
                    "An alien happily eats a giant ice cream cone",
                ],
                3: [
                    "A flying saucer lands on a quiet street",
                    "An alien hands coins to an ice cream vendor",
                    "The alien flies away licking an ice cream cone",
                ],
                4: [
                    "A glowing UFO descends from space",
                    "A green alien walks up to an ice cream truck",
                    "The alien pays with shiny space coins",
                    "The alien beams up holding a double-scoop cone",
                ],
                5: [
                    "A flying saucer zooms past the moon",
                    "The UFO parks next to a colorful ice cream truck",
                    "A green alien points at the ice cream menu",
                    "A shocked vendor hands over a giant cone",
                    "The alien flies back into space licking ice cream",
                ],
            },
        },
    ],
    RoomCategory.MYSTERY: [
        {
            "sentence": "A detective discovered the missing diamond inside a birthday cake.",
            "splits": {
                1: ["A detective discovered the missing diamond inside a birthday cake."],
                2: [
                    "A detective searches a room with a magnifying glass",
                    "A sparkling diamond is hidden inside a sliced birthday cake",
                ],
                3: [
                    "An empty glass case with muddy footprints",
                    "A detective inspects a giant birthday cake",
                    "Cutting the cake reveals the missing diamond",
                ],
                4: [
                    "A broken glass display case in a museum",
                    "A detective follows frosting footprints",
                    "The detective examines a frosted birthday cake",
                    "A sparkling blue diamond sits inside a cake slice",
                ],
                5: [
                    "An empty pedestal with a 'Missing Diamond' sign",
                    "A detective uses a magnifying glass on the floor",
                    "The trail leads to a giant birthday cake",
                    "The detective slices the cake with a knife",
                    "A sparkling diamond shines inside the cake",
                ],
            },
        },
    ],
    RoomCategory.ANIMALS: [
        {
            "sentence": "A penguin won first place in a desert surfing contest.",
            "splits": {
                1: ["A penguin won first place in a desert surfing contest."],
                2: [
                    "A penguin surfs down a giant sand dune",
                    "The penguin holds a golden trophy in the desert",
                ],
                3: [
                    "A penguin arrives in a sunny desert with a surfboard",
                    "The penguin rides a huge wave of sand",
                    "Cheering camels hand the penguin a trophy",
                ],
                4: [
                    "A penguin wears sunglasses in a hot desert",
                    "The penguin balances on a surfboard on sand",
                    "Sand splashes behind the surfing penguin",
                    "The penguin stands on a podium with a gold trophy",
                ],
                5: [
                    "A desert banner reads 'Sand Surfing Contest'",
                    "A penguin waxes a surfboard next to a cactus",
                    "The penguin surfs fast down a tall sand dune",
                    "Camels and lizards cheer from the sidelines",
                    "The penguin holds up a shiny #1 trophy",
                ],
            },
        },
    ],
    RoomCategory.SCHOOL: [
        {
            "sentence": "A robot replaced the math teacher and only taught dance moves.",
            "splits": {
                1: ["A robot replaced the math teacher and only taught dance moves."],
                2: [
                    "A robot stands at a classroom chalkboard",
                    "Students dance at their desks instead of doing math",
                ],
                3: [
                    "A robot walks into a math classroom",
                    "The robot crosses out equations and turns on a boombox",
                    "The whole class dances under a disco ball",
                ],
                4: [
                    "A math classroom with equations on the board",
                    "A robot teacher erases the math problems",
                    "The robot demonstrates a funky dance move",
                    "All the students dance happily in class",
                ],
                5: [
                    "A tired math teacher leaves the classroom",
                    "A shiny robot rolls up to the chalkboard",
                    "The robot draws dance steps instead of numbers",
                    "A boombox blasts music with floating notes",
                    "Students and the robot dance under a disco ball",
                ],
            },
        },
    ],
    RoomCategory.OFFICE: [
        {
            "sentence": "A cat became the boss and fired the coffee machine.",
            "splits": {
                1: ["A cat became the boss and fired the coffee machine."],
                2: [
                    "A cat wearing a necktie sits at the boss's desk",
                    "The cat kicks a broken coffee machine out the door",
                ],
                3: [
                    "A cat in a suit takes over the boss's chair",
                    "The cat glares at a sputtering coffee machine",
                    "The coffee machine leaves carrying a cardboard box",
                ],
                4: [
                    "A cat wearing a tie sits behind a 'BOSS' nameplate",
                    "The cat pushes a mug off the desk",
                    "The cat points angrily at a broken coffee machine",
                    "The coffee machine walks out holding a box",
                ],
                5: [
                    "Office workers stare at a cat in a suit",
                    "The cat sits in the big boss chair",
                    "A coffee machine sprays coffee everywhere",
                    "The cat stamps 'FIRED' on a paper",
                    "The sad coffee machine leaves with a cardboard box",
                ],
            },
        },
    ],
    RoomCategory.RANDOM_CHAOS: [
        {
            "sentence": "A banana rode a unicycle through a supermarket.",
            "splits": {
                1: ["A banana rode a unicycle through a supermarket."],
                2: [
                    "A giant banana balances on a unicycle",
                    "The banana crashes through supermarket aisles",
                ],
                3: [
                    "A banana hops onto a one-wheeled unicycle",
                    "The banana zooms past shocked shoppers",
                    "Soup cans and groceries fly everywhere",
                ],
                4: [
                    "A banana with arms and legs mounts a unicycle",
                    "The banana pedals fast down a grocery aisle",
                    "A pyramid of soup cans topples over",
                    "A cashier drops groceries in pure shock",
                ],
                5: [
                    "A giant banana enters a supermarket",
                    "The banana hops onto a one-wheeled unicycle",
                    "It zooms past a shocked shopper with a cart",
                    "Soup cans and cereal boxes fly into the air",
                    "The banana rides out leaving a slippery peel behind",
                ],
            },
        },
    ],
}


def pick_story_for_round(
    category: RoomCategory, num_artists: int
) -> tuple[str, list[str]]:
    """Return (main_sentence, list_of_prompts_for_each_artist)."""
    stories = STORIES_BY_CATEGORY.get(category) or STORIES_BY_CATEGORY[RoomCategory.COMEDY]
    story = random.choice(stories)
    sentence = story["sentence"]

    if num_artists <= 0:
        return sentence, []

    splits = story["splits"]
    if num_artists in splits:
        return sentence, splits[num_artists]

    # For 6+ artists, cycle cleanly through the 5-part story beats
    base = splits[5]
    return sentence, [base[i % len(base)] for i in range(num_artists)]
