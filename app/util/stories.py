import random
from typing import TypedDict
from app.schema.room import RoomCategory


class StoryEntry(TypedDict):
    sentence: str


STORIES_BY_CATEGORY: dict[RoomCategory, list[StoryEntry]] = {
    RoomCategory.COMEDY: [
        {"sentence": "A dog stole a pizza from a kingdom."},
        {"sentence": "A cat became a chef and burned down the kitchen."},
        {"sentence": "A monkey opened a bank to steal its own bananas."},
        {"sentence": "A penguin walked into a restaurant and ordered hot soup."},
        {"sentence": "A chicken challenged a robot to a dance battle."},
    ],
    RoomCategory.FANTASY: [
        {"sentence": "A wizard accidentally turned his dragon into a giant frog."},
        {"sentence": "A princess discovered a magical sword inside a pumpkin."},
        {"sentence": "A tiny fairy defeated a giant sleeping monster."},
        {"sentence": "A dragon stole the king's golden crown."},
        {"sentence": "A wizard opened a portal to a world made of candy."},
    ],
    RoomCategory.FAMILY_FRIENDLY: [
        {"sentence": "A squirrel built a treehouse out of pancakes."},
        {"sentence": "A little boy taught his dog how to ride a bicycle."},
        {"sentence": "A teddy bear organized a surprise birthday party."},
        {"sentence": "A rabbit opened a vegetable shop in the forest."},
        {"sentence": "A family of ducks went camping in the mountains."},
    ],
    RoomCategory.ADVENTURE: [
        {"sentence": "A pirate found a treasure chest full of rubber ducks."},
        {"sentence": "An explorer discovered a hidden city under the ocean."},
        {"sentence": "A brave knight entered a mysterious haunted castle."},
        {"sentence": "A treasure hunter found a golden map inside a bottle."},
        {"sentence": "A young adventurer climbed a mountain to find a lost eagle."},
    ],
    RoomCategory.SCI_FI: [
        {"sentence": "An alien landed on Earth just to buy ice cream."},
        {"sentence": "A robot accidentally became the president of Mars."},
        {"sentence": "A spaceship discovered a planet made entirely of chocolate."},
        {"sentence": "An astronaut found a mysterious creature on the moon."},
        {"sentence": "A time traveler accidentally visited the dinosaur age."},
    ],
    RoomCategory.MYSTERY: [
        {
            "sentence": "A detective discovered the missing diamond inside a birthday cake."
        },
        {
            "sentence": "A mysterious stranger left a secret message inside a library book."
        },
        {"sentence": "Someone stole the king's golden shoes during a royal party."},
        {"sentence": "A detective found strange footprints leading to an empty room."},
        {"sentence": "A hidden treasure appeared behind an old family portrait."},
    ],
    RoomCategory.ANIMALS: [
        {"sentence": "A penguin won first place in a desert surfing contest."},
        {"sentence": "A lion opened a hair salon for jungle animals."},
        {"sentence": "A giraffe tried to hide inside a tiny treehouse."},
        {"sentence": "A group of monkeys started a banana delivery service."},
        {"sentence": "A turtle won a race against a sports car."},
    ],
    RoomCategory.SCHOOL: [
        {"sentence": "A robot replaced the math teacher and only taught dance moves."},
        {"sentence": "A student brought a real dinosaur to school."},
        {"sentence": "The school principal turned into a giant talking pencil."},
        {"sentence": "A classroom discovered a secret tunnel under the floor."},
        {"sentence": "A teacher accidentally made every student invisible."},
    ],
    RoomCategory.OFFICE: [
        {"sentence": "A cat became the boss and fired the coffee machine."},
        {
            "sentence": "An office worker accidentally sent a love letter to the entire company."
        },
        {"sentence": "A robot joined the office and refused to do paperwork."},
        {
            "sentence": "The manager announced that all meetings would happen underwater."
        },
        {"sentence": "An employee brought a goat to an important business meeting."},
    ],
    RoomCategory.RANDOM_CHAOS: [
        {"sentence": "A banana rode a unicycle through a supermarket."},
        {"sentence": "A giant chicken invaded a city wearing sunglasses."},
        {"sentence": "A flying pizza delivered itself to the moon."},
        {
            "sentence": "A refrigerator started singing opera in the middle of the street."
        },
        {"sentence": "A dinosaur became a professional skateboarder."},
    ],
}


def pick_story_for_round(category: RoomCategory) -> str:
    """Return one random sentence for the selected category."""
    stories = STORIES_BY_CATEGORY.get(
        category,
        STORIES_BY_CATEGORY[RoomCategory.COMEDY],
    )

    return random.choice(stories)["sentence"]
