import random

from app.schema.room import RoomCategory

MIN_ARTISTS = 1
MAX_ARTISTS = 7

# Layout: STORIES_BY_CATEGORY[category][artist_count] -> list of sentences.
#
# Writing rule: a sentence for N artists contains at least N separate things
# to draw (characters, objects, places, actions), so every artist can claim
# a different part. All artists see the same sentence and split it by talking.
#
# Every bucket holds 5 sentences, so a room can play 5 rounds with the same
# team size and never see a repeat.

STORIES_BY_CATEGORY: dict[RoomCategory, dict[int, list[str]]] = {
    # ------------------------------------------------------------------ COMEDY
    RoomCategory.COMEDY: {
        1: [
            "A dog runs away with a pizza.",
            "A cat slips on a banana peel.",
            "A chicken wears big sunglasses.",
            "A penguin carries a giant cake.",
            "A monkey rides a tiny bicycle.",
        ],
        2: [
            "A dog steals a pizza from a picnic table.",
            "A cat chef flips pancakes onto the floor.",
            "A goat eats a clown's balloon.",
            "A penguin pours soup into a giant hat.",
            "A monkey juggles bananas on a skateboard.",
        ],
        3: [
            "A cat chef flips a pancake onto a surprised dog.",
            "A penguin serves soup to a screaming customer.",
            "A monkey stacks bananas beside a tiny bank.",
            "A chicken and a robot dance under disco lights.",
            "A dog in a tie drives a tiny car.",
        ],
        4: [
            "A penguin in a tall hat serves soup to a surprised customer.",
            "A cat in a chef hat drops a cake on a sleeping dog.",
            "A monkey throws bananas at a robot in a kitchen.",
            "A goat in sunglasses eats a pizza on a rooftop.",
            "A chicken rides a skateboard past a clown with balloons.",
        ],
        5: [
            "A monkey in a hat stacks bananas beside a tiny bank while a guard watches.",
            "A chicken and a robot dance under disco lights while a cat DJ spins records.",
            "A cat chef throws pancakes at a dog while a penguin waiter hides under a table.",
            "A goat in sunglasses eats a pizza on a rooftop beside a surprised pigeon.",
            "A dog in a tie drives a tiny car past a cow and a stop sign.",
        ],
        6: [
            "A penguin in a tall hat serves soup to a customer while a cat plays piano and a dog dances.",
            "A monkey in a hat stacks bananas beside a tiny bank while a guard and a parrot watch.",
            "A chicken in sunglasses rides a skateboard past a clown, a hot dog stand, and a sleeping cat.",
            "A cat chef throws pancakes at a dog while a penguin waiter hides under a table with a pizza.",
            "A goat in sunglasses eats a pizza on a rooftop while a pigeon and a robot watch the sunset.",
        ],
        7: [
            "A pirate in a red hat steals a pizza from a chef and rides a dolphin across the sea while seagulls chase him.",
            "A cat chef flips pancakes onto a dog's head while a penguin, a monkey, and a goat cheer in the kitchen.",
            "A chicken in sunglasses and a robot dance under disco lights while a cat DJ spins records and a cow claps.",
            "A monkey in a hat stacks bananas beside a tiny bank while a guard, a parrot, and a sleeping dog watch.",
            "A dog in a tie drives a tiny car past a cow, a tree, a stop sign, and a flying pig.",
        ],
    },
    # ----------------------------------------------------------------- FANTASY
    RoomCategory.FANTASY: {
        1: [
            "A wizard holds a glowing staff.",
            "A dragon sleeps on a pile of gold.",
            "A princess wears a tall crown.",
            "A fairy sits on a mushroom.",
            "A knight raises a shining sword.",
        ],
        2: [
            "A wizard rides a dragon over a castle.",
            "A princess pulls a glowing sword from a stone.",
            "A fairy sleeps inside a glowing lantern.",
            "A knight fights a tiny dragon.",
            "A troll eats a giant sandwich.",
        ],
        3: [
            "A tiny fairy faces a monster beside a mushroom.",
            "A dragon flies over a castle with a crown in its claws.",
            "A wizard opens a portal as candy spills out.",
            "A knight rides a unicorn across a bridge.",
            "A mermaid hands a magic pearl to a sleeping giant.",
        ],
        4: [
            "A wizard turns a king into a frog during a royal dinner.",
            "A princess and a dragon drink tea in a castle garden.",
            "A knight guards a bridge while a troll holds a golden key.",
            "A fairy leads a rabbit with a lantern through a dark forest.",
            "A giant sits on a mountain and eats a tiny castle with a spoon.",
        ],
        5: [
            "A wizard opens a portal in a tower as candy spills out and a cat runs away.",
            "A knight and a dragon share a feast at a long table with candles.",
            "A princess pulls a glowing sword from a stone while a wizard and an owl watch.",
            "A mermaid gives a magic pearl to a sleeping giant beside a sunken ship and a treasure chest.",
            "A unicorn with a rainbow mane jumps over a river while a fairy and a frog cheer.",
        ],
        6: [
            "A wizard in a tall hat opens a portal in a tower as candy spills out and a cat and an owl run away.",
            "A knight and a dragon share a feast at a long table while a fairy lights candles and a troll plays a drum.",
            "A princess pulls a glowing sword from a stone while a wizard, an owl, and a crowd of elves watch.",
            "A mermaid gives a magic pearl to a sleeping giant beside a sunken ship, a treasure chest, and a crab.",
            "A unicorn with a rainbow mane jumps over a river while a fairy, a frog, and a knight cheer on a bridge.",
        ],
        7: [
            "A wizard in a tall hat turns a king into a frog at a royal dinner while a queen faints and a dog eats the cake.",
            "A dragon wearing a crown flies over a castle while a knight, a princess, and a wizard wave from the towers and a bird follows.",
            "A fairy leads a rabbit with a lantern through a dark forest past a mushroom, an owl, a river, and a bridge.",
            "A giant sits on a mountain and eats a tiny castle with a spoon while a dragon, a knight, and a cloud watch.",
            "A unicorn with a rainbow mane jumps over a river while a fairy, a frog, a knight, and a wizard cheer from a bridge.",
        ],
    },
    # --------------------------------------------------------- FAMILY FRIENDLY
    RoomCategory.FAMILY_FRIENDLY: {
        1: [
            "A squirrel climbs a tall tree.",
            "A boy flies a red kite.",
            "A teddy bear wears a party hat.",
            "A rabbit eats a big carrot.",
            "A girl blows a bubble.",
        ],
        2: [
            "A squirrel builds a treehouse with a ladder.",
            "A boy rides a bike beside his dog.",
            "A girl holds an umbrella in the rain.",
            "A duck wears rain boots.",
            "A grandma bakes a giant cookie.",
        ],
        3: [
            "A teddy bear wears a party hat beside a cake.",
            "A rabbit sells carrots from a wooden stall.",
            "A boy builds a sandcastle with a bucket on the beach.",
            "A girl waters flowers with a tiny watering can.",
            "A dad and a kid roast marshmallows at a campfire.",
        ],
        4: [
            "A boy rides a bike as his dog runs beside him under the sun.",
            "Two ducks camp beside a tent and a campfire under pine trees.",
            "A girl feeds a goat at a farm fence while a chicken watches.",
            "A family eats pancakes at a table with a vase of flowers.",
            "A kid in a raincoat jumps in a puddle beside a snail.",
        ],
        5: [
            "A squirrel builds a treehouse with a ladder while a bird and a rabbit bring leaves.",
            "A teddy bear in a party hat sits beside a cake with candles and a balloon.",
            "A girl feeds a goat at a farm fence while a chicken and a cow watch the sunrise.",
            "A boy and his dog fly a kite beside a lake while a duck swims by.",
            "A grandma bakes cookies in a kitchen while a cat naps on a chair and a kid waits with a plate.",
        ],
        6: [
            "A family has a picnic on a blanket with a basket, a watermelon, a kite, and a dog.",
            "A squirrel builds a treehouse with a ladder while a bird, a rabbit, and a fox bring leaves and a hammer.",
            "A teddy bear in a party hat sits beside a cake with candles while a balloon floats over a gift box and a puppy.",
            "A boy and his dog fly a kite beside a lake while a duck, a turtle, and a fish watch from the water.",
            "A girl feeds a goat at a farm fence while a chicken, a cow, and a pig watch a tractor go by.",
        ],
        7: [
            "A family camps by a lake with a tent, a campfire, a canoe, a guitar, a dog, and a bright moon.",
            "A girl and a boy build a snowman with a carrot nose, a scarf, a hat, and two buttons while a dog watches.",
            "A baker sells cupcakes at a market stall while a child holds a balloon, a dog sits, and a bird steals a cookie.",
            "A squirrel builds a treehouse with a ladder while a bird, a rabbit, a fox, and an owl bring leaves, a hammer, and a flag.",
            "A boy rides a bike with a basket past a bakery, a fountain, a cat, and a mailbox while his dog runs beside him.",
        ],
    },
    # --------------------------------------------------------------- ADVENTURE
    RoomCategory.ADVENTURE: {
        1: [
            "A pirate holds a treasure map.",
            "An explorer wears a big backpack.",
            "A knight stands behind a shield.",
            "A sailor steers a small boat.",
            "A climber hangs from a rope.",
        ],
        2: [
            "A pirate opens a treasure chest on a beach.",
            "An explorer rows a boat toward a cave.",
            "A knight stands before a castle.",
            "A climber plants a flag on a mountain.",
            "A diver finds a golden key underwater.",
        ],
        3: [
            "A treasure map and a key lie on a wooden table.",
            "An explorer climbs a mountain with a flag and a backpack.",
            "A pirate digs under a palm tree with a shovel.",
            "An explorer crosses a rope bridge over a river.",
            "A sailor sees a giant octopus beside a small boat.",
        ],
        4: [
            "A pirate opens a treasure chest on a beach under a palm tree.",
            "An explorer rows a boat toward a cave while a parrot sits on his shoulder.",
            "A knight with a shield walks toward a castle across a bridge.",
            "A diver finds a golden key beside a shipwreck and a fish.",
            "A climber plants a flag on a snowy mountain beside a tent.",
        ],
        5: [
            "A pirate opens a treasure chest on a beach under a palm tree while a crab watches.",
            "An explorer rows a boat toward a cave while a parrot sits on his shoulder and a map flies away.",
            "A knight with a shield crosses a bridge toward a castle while a dragon peeks from a tower.",
            "A diver finds a golden key beside a shipwreck while a shark and an octopus watch.",
            "A climber plants a flag on a snowy mountain beside a tent, a rope, and a sleeping dog.",
        ],
        6: [
            "A pirate opens a treasure chest on a beach under a palm tree while a crab, a parrot, and a monkey watch.",
            "An explorer rows a boat toward a cave while a parrot sits on his shoulder, a map flies away, and a crocodile follows.",
            "A knight with a shield crosses a bridge toward a castle while a dragon peeks from a tower and a bat flies by.",
            "A diver finds a golden key beside a shipwreck while a shark, an octopus, and a turtle watch.",
            "A climber plants a flag on a snowy mountain beside a tent, a rope, a sleeping dog, and a rising sun.",
        ],
        7: [
            "A pirate captain steers a ship through a storm while a parrot holds a map, a sailor climbs the mast, and lightning hits a rock.",
            "Explorers cross a jungle river on a rope bridge while a monkey steals a hat, a snake hangs from a tree, and a crocodile waits.",
            "A knight with a shield crosses a bridge toward a castle while a dragon peeks from a tower, a bat flies by, a princess waves, and a moon rises.",
            "A treasure hunter digs under a palm tree beside a shipwreck while a crab holds a key, a parrot watches, a chest peeks from the sand, and the sun sets.",
            "A climber plants a flag on a snowy mountain beside a tent, a rope, a sleeping dog, a campfire, and a rising sun.",
        ],
    },
    # ------------------------------------------------------------------ SCI-FI
    RoomCategory.SCI_FI: {
        1: [
            "An alien eats ice cream.",
            "A robot waves a flag.",
            "An astronaut floats in space.",
            "A spaceship flies past a star.",
            "A robot holds a flower.",
        ],
        2: [
            "An alien eats ice cream beside a flying saucer.",
            "A robot plants a flag on Mars.",
            "An astronaut waves beside a moon rover.",
            "A spaceship lands on a ringed planet.",
            "A robot walks a tiny alien dog.",
        ],
        3: [
            "A spaceship flies past a ringed planet and stars.",
            "An astronaut waves beside a moon rover and a flag.",
            "A robot plants a flag on Mars beside a rocket.",
            "An astronaut meets a dinosaur beside a glowing clock.",
            "A robot chef cooks soup for a green alien.",
        ],
        4: [
            "An alien eats ice cream beside a flying saucer while a cow floats upward.",
            "A robot waiter serves pizza to an astronaut and an alien at a space cafe.",
            "An astronaut plants a flag on the moon beside a rover and Earth.",
            "A spaceship flies past a ringed planet while a tiny robot waves from a window.",
            "A robot dog chases a green alien past a rocket on a space station.",
        ],
        5: [
            "An alien eats ice cream beside a flying saucer while a cow floats upward and a farmer stares.",
            "A robot waiter serves pizza to an astronaut and an alien at a space cafe with a glowing menu.",
            "An astronaut plants a flag on the moon beside a rover while an alien peeks from a crater.",
            "A spaceship flies past a ringed planet while a tiny robot waves from a window and a comet streaks by.",
            "A robot dog chases a green alien past a rocket on a space station while an astronaut laughs.",
        ],
        6: [
            "An alien eats ice cream beside a flying saucer while a cow floats upward, a farmer stares, and a robot takes a photo.",
            "A robot waiter serves pizza to an astronaut and an alien at a space cafe while a comet crosses the window and a cat sleeps on the table.",
            "An astronaut plants a flag on the moon beside a rover while an alien peeks from a crater and Earth glows above a tiny rocket.",
            "A spaceship flies past a ringed planet while a tiny robot waves from a window, a comet streaks by, and an asteroid spins.",
            "A robot dog chases a green alien past a rocket on a space station while an astronaut laughs and a satellite spins overhead.",
        ],
        7: [
            "An alien in a party hat eats ice cream beside a flying saucer while a cow floats upward, a farmer stares, a robot takes a photo, and a barn glows.",
            "A robot waiter serves pizza to an astronaut and an alien at a space cafe while a comet crosses the window, a cat sleeps on the table, and a moon glows.",
            "An astronaut plants a flag on the moon beside a rover while an alien peeks from a crater, Earth glows above, a tiny rocket lands, and a robot waves.",
            "A giant spaceship flies past a ringed planet while a tiny robot waves from a window, a comet streaks by, an asteroid spins, and a whale floats in space.",
            "A robot dog chases a green alien past a rocket on a space station while an astronaut laughs, a satellite spins, a UFO hovers, and stars twinkle.",
        ],
    },
    # ----------------------------------------------------------------- MYSTERY
    RoomCategory.MYSTERY: {
        1: [
            "A detective holds a magnifying glass.",
            "A thief carries a sack of money.",
            "A butler holds a silver tray.",
            "A cat sits beside a candle.",
            "A ghost hides under a sheet.",
        ],
        2: [
            "A detective inspects a diamond with a magnifying glass.",
            "A thief runs away with the king's shoes.",
            "A butler finds a key under a rug.",
            "A cat knocks a vase off a shelf.",
            "A ghost reads a book in a library.",
        ],
        3: [
            "A detective follows footprints toward a half open door.",
            "A thief hides behind a curtain holding a bag of gold.",
            "A butler carries a tray past a sleeping dog and a candle.",
            "A treasure chest hides behind a painting on a wall.",
            "A cat watches a mouse hold a tiny key.",
        ],
        4: [
            "A detective in a hat inspects a diamond with a magnifying glass beside a locked safe.",
            "A thief climbs through a window with a sack while a cat watches from a sofa.",
            "A butler finds a key under a rug while a candle burns and a dog sleeps.",
            "A ghost in a hat reads a book in a library beside a candle and a cat.",
            "A treasure chest hides behind a painting while a mouse holds a key and a candle burns.",
        ],
        5: [
            "A detective in a hat inspects a diamond with a magnifying glass beside a locked safe while a cat watches.",
            "A thief climbs through a window with a sack of money while a cat watches from a sofa and a clock strikes midnight.",
            "A butler finds a key under a rug while a candle burns, a dog sleeps, and a ghost peeks from a closet.",
            "A ghost in a hat reads a book in a library beside a candle, a cat, and a tall ladder.",
            "A treasure chest hides behind a painting while a mouse holds a key, a candle burns, and a detective peeks through the door.",
        ],
        6: [
            "A detective in a hat inspects a diamond with a magnifying glass beside a locked safe while a cat watches and a thief hides under a table.",
            "A thief climbs through a window with a sack of money while a cat watches from a sofa, a clock strikes midnight, and a butler sleeps on a chair.",
            "A butler finds a key under a rug while a candle burns, a dog sleeps, a ghost peeks from a closet, and a detective waits at the door.",
            "A ghost in a hat reads a book in a library beside a candle, a cat, a tall ladder, and a mouse in a teacup.",
            "A treasure chest hides behind a painting while a mouse holds a key, a candle burns, a detective peeks through the door, and a parrot watches.",
        ],
        7: [
            "A detective in a hat inspects a diamond with a magnifying glass beside a locked safe while a cat watches, a thief hides under a table, a clock strikes midnight, and a candle burns.",
            "A thief climbs through a window with a sack of money while a cat watches from a sofa, a clock strikes midnight, a butler sleeps on a chair, and a dog hides under a rug.",
            "A butler finds a key under a rug while a candle burns, a dog sleeps, a ghost peeks from a closet, a detective waits at the door, and a moon glows outside.",
            "A ghost in a hat reads a book in a library beside a candle, a cat, a tall ladder, a mouse in a teacup, and a sleeping owl.",
            "A treasure chest hides behind a painting while a mouse holds a key, a candle burns, a detective peeks through the door, a parrot watches, and a spider hangs from a lamp.",
        ],
    },
    # ----------------------------------------------------------------- ANIMALS
    RoomCategory.ANIMALS: {
        1: [
            "A giraffe wears a scarf.",
            "A turtle carries a tiny umbrella.",
            "A lion sits on a throne.",
            "A penguin slides on ice.",
            "An elephant sprays water.",
        ],
        2: [
            "A penguin surfs a big wave.",
            "A lion trims a zebra's hair with scissors.",
            "A giraffe squeezes into a tiny treehouse.",
            "A turtle races a red sports car.",
            "An elephant sprays a monkey with water.",
        ],
        3: [
            "A penguin surfs beside a cactus in the desert.",
            "A lion trims a zebra's stripes with scissors in a salon.",
            "Monkeys carry bananas in delivery baskets.",
            "A turtle races a red sports car on a track.",
            "An elephant balances on a ball while a mouse watches.",
        ],
        4: [
            "A giraffe squeezes into a tiny treehouse while a bird sits on its head.",
            "A panda eats noodles with chopsticks beside a frog and a teapot.",
            "A kangaroo carries a picnic basket while a koala sits in its pouch.",
            "A fox in a tie sells apples from a cart to a surprised rabbit.",
            "A bear fishes in a river with a net while a duck steals the fish.",
        ],
        5: [
            "A penguin surfs beside a cactus in the desert while a camel and a snake watch.",
            "A lion trims a zebra's stripes with scissors in a salon while a monkey holds a mirror.",
            "A turtle races a red sports car on a track while a rabbit sleeps and a flag waves.",
            "A panda eats noodles with chopsticks beside a frog, a teapot, and a candle.",
            "A kangaroo carries a picnic basket while a koala sits in its pouch and a bird flies above.",
        ],
        6: [
            "A penguin surfs beside a cactus in the desert while a camel, a snake, and a vulture watch from the dunes.",
            "A lion trims a zebra's stripes with scissors in a salon while a monkey holds a mirror and a parrot reads a magazine.",
            "A turtle races a red sports car on a track while a rabbit sleeps, a flag waves, and a crowd of ducks cheers.",
            "A panda eats noodles with chopsticks beside a frog, a teapot, a candle, and a sleeping cat.",
            "A kangaroo carries a picnic basket while a koala sits in its pouch, a bird flies above, and a snail follows.",
        ],
        7: [
            "A penguin in sunglasses surfs beside a cactus in the desert while a camel, a snake, a vulture, and a lizard watch from the dunes.",
            "A lion trims a zebra's stripes with scissors in a salon while a monkey holds a mirror, a parrot reads a magazine, and a hippo waits in a chair.",
            "A turtle races a red sports car on a track while a rabbit sleeps, a flag waves, a crowd of ducks cheers, and a fox sells popcorn.",
            "A panda eats noodles with chopsticks beside a frog, a teapot, a candle, a sleeping cat, and a bamboo lamp.",
            "A kangaroo carries a picnic basket while a koala sits in its pouch, a bird flies above, a snail follows, and a bee buzzes by a flower.",
        ],
    },
    # ------------------------------------------------------------------ SCHOOL
    RoomCategory.SCHOOL: {
        1: [
            "A teacher holds a giant pencil.",
            "A student reads a thick book.",
            "A robot erases a chalkboard.",
            "A kid carries a heavy backpack.",
            "A dinosaur sits at a desk.",
        ],
        2: [
            "A robot teaches a class of cats.",
            "A student leads a dinosaur through the school gates.",
            "A giant pencil stands beside a desk.",
            "A kid paints a rainbow on a classroom wall.",
            "A teacher reads a book to sleepy owls.",
        ],
        3: [
            "A robot writes on a chalkboard as students watch.",
            "A giant pencil stands beside the principal's desk.",
            "A student feeds a goldfish beside a globe and a book.",
            "A teacher rides a skateboard down a school hallway.",
            "A kid and a bear share lunch at a cafeteria table.",
        ],
        4: [
            "A student leads a dinosaur through the school gates while a teacher waves.",
            "Students find a tunnel under a classroom rug with a flashlight.",
            "A robot writes on a chalkboard while students watch and a cat sleeps on a desk.",
            "A teacher in glasses points at a giant map while a bird flies through a window.",
            "A kid paints a rainbow on a classroom wall while a dog holds the paint bucket.",
        ],
        5: [
            "A student leads a dinosaur through the school gates while a teacher waves and a bus waits nearby.",
            "Students find a tunnel under a classroom rug with a flashlight while a goldfish and a teacher watch.",
            "A robot writes on a chalkboard while students watch, a cat sleeps on a desk, and a clock ticks.",
            "A teacher in glasses points at a giant map while a bird flies through a window and a student raises a hand.",
            "A kid paints a rainbow on a classroom wall while a dog holds the paint bucket and a teacher claps.",
        ],
        6: [
            "A student leads a dinosaur through the school gates while a teacher waves, a bus waits, and a crossing guard holds a stop sign.",
            "Students find a tunnel under a classroom rug with a flashlight while a goldfish watches, a teacher faints, and a globe rolls away.",
            "A robot writes on a chalkboard while students watch, a cat sleeps on a desk, a clock ticks, and a plant grows tall.",
            "A teacher in glasses points at a giant map while a bird flies through a window, a student raises a hand, and a rabbit hides under a desk.",
            "A kid paints a rainbow on a classroom wall while a dog holds the paint bucket, a teacher claps, a bird sings, and a frog sits on a chair.",
        ],
        7: [
            "A student leads a dinosaur through the school gates while a teacher waves, a bus waits, a crossing guard holds a stop sign, and a flag flies over the building.",
            "Students find a tunnel under a classroom rug with a flashlight while a goldfish watches, a teacher faints, a globe rolls away, and a bell rings.",
            "A robot writes on a chalkboard while students watch, a cat sleeps on a desk, a clock ticks, a plant grows tall, and a bird sits on a lamp.",
            "A teacher in glasses points at a giant map while a bird flies through a window, a student raises a hand, a rabbit hides under a desk, and a bell rings.",
            "A kid paints a rainbow on a classroom wall while a dog holds the paint bucket, a teacher claps, a bird sings, a frog sits on a chair, and the sun shines through a window.",
        ],
    },
    # ------------------------------------------------------------------ OFFICE
    RoomCategory.OFFICE: {
        1: [
            "A cat wears a tie.",
            "A worker drinks a giant coffee.",
            "A robot types on a keyboard.",
            "A man holds a tall stack of papers.",
            "A woman waves from a desk.",
        ],
        2: [
            "A cat in a tie points at a worker.",
            "A worker mails a giant love letter.",
            "A robot makes coffee in a kitchen.",
            "A dog sits in a boss's chair.",
            "A goat eats a stack of papers.",
        ],
        3: [
            "A robot types at a desk beside paper stacks.",
            "Office workers meet around a table underwater.",
            "A goat stands on a conference table among papers.",
            "A worker spills coffee on a laptop while a cat watches.",
            "A penguin delivers mail to a sleeping boss.",
        ],
        4: [
            "A cat in a tie points at office workers while a robot serves coffee.",
            "A worker pushes a giant love letter toward a mailbox while a dog watches.",
            "A robot types at a desk beside paper stacks while a plant droops and a clock ticks.",
            "Office workers meet around a table underwater while a fish serves coffee.",
            "A goat stands on a conference table among papers while a boss faints.",
        ],
        5: [
            "A cat in a tie points at office workers while a robot serves coffee and a plant wears a hat.",
            "A worker pushes a giant love letter toward a mailbox while a dog watches and a bird holds a stamp.",
            "A robot types at a desk beside paper stacks while a plant droops, a clock ticks, and a mug spills.",
            "Office workers meet around a table underwater while a fish serves coffee and a crab holds a clipboard.",
            "A goat stands on a conference table among papers while a boss faints and a cat takes notes.",
        ],
        6: [
            "A cat in a tie points at office workers while a robot serves coffee, a plant wears a hat, and a dog sleeps under a desk.",
            "A worker pushes a giant love letter toward a mailbox while a dog watches, a bird holds a stamp, and a cat rides a scooter.",
            "A robot types at a desk beside paper stacks while a plant droops, a clock ticks, a mug spills, and a cat naps on a keyboard.",
            "Office workers meet around a table underwater while a fish serves coffee, a crab holds a clipboard, and a turtle presents a chart.",
            "A goat stands on a conference table among papers while a boss faints, a cat takes notes, a duck holds a phone, and a window breaks.",
        ],
        7: [
            "A cat in a tie points at office workers while a robot serves coffee, a plant wears a hat, a dog sleeps under a desk, and a clock flies out of a window.",
            "A worker pushes a giant love letter toward a mailbox while a dog watches, a bird holds a stamp, a cat rides a scooter, and a boss waves from a window.",
            "A robot types at a desk beside paper stacks while a plant droops, a clock ticks, a mug spills, a cat naps on a keyboard, and a bird sits on a lamp.",
            "Office workers meet around a table underwater while a fish serves coffee, a crab holds a clipboard, a turtle presents a chart, and a shark peeks through the door.",
            "A goat stands on a conference table among papers while a boss faints, a cat takes notes, a duck holds a phone, a window breaks, and a pigeon flies in.",
        ],
    },
    # ------------------------------------------------------------ RANDOM CHAOS
    RoomCategory.RANDOM_CHAOS: {
        1: [
            "A banana rides a unicycle.",
            "A giant chicken wears sunglasses.",
            "A pizza with wings flies.",
            "A fridge sings a song.",
            "A dinosaur skateboards.",
        ],
        2: [
            "A toaster chases a flying sock.",
            "A cactus wears a tiny hat.",
            "A giant spoon dances with a fork.",
            "A potato rides a red bicycle.",
            "A cloud sneezes on a sleeping cow.",
        ],
        3: [
            "A banana rides a unicycle past grocery shelves.",
            "A giant chicken wears sunglasses on a city street.",
            "A pizza with wings flies past the moon.",
            "A fridge sings on the sidewalk with music notes.",
            "A dinosaur skateboards past traffic cones.",
        ],
        4: [
            "A banana rides a unicycle past a toaster and a sleeping cow.",
            "A giant chicken in sunglasses buys ice cream from a robot on a city street.",
            "A pizza with wings chases a spoon past the moon.",
            "A singing fridge wears a hat beside a dancing mailbox and a lamp.",
            "A dinosaur skateboards past traffic cones while a cloud rains confetti.",
        ],
        5: [
            "A banana rides a unicycle past a toaster, a sleeping cow, and a floating balloon.",
            "A giant chicken in sunglasses buys ice cream from a robot on a city street while a pigeon takes a photo.",
            "A pizza with wings chases a spoon past the moon while a cat in a spacesuit waves and stars twinkle.",
            "A singing fridge wears a hat beside a dancing mailbox, a lamp, a snowman, and a bike.",
            "A dinosaur skateboards past traffic cones while a cloud rains confetti and a banana and a fish clap.",
        ],
        6: [
            "A banana rides a unicycle past a toaster, a sleeping cow, a floating balloon, and a dancing lamp.",
            "A giant chicken in sunglasses buys ice cream from a robot on a city street while a pigeon takes a photo and a dog plays drums.",
            "A pizza with wings chases a spoon past the moon while a cat in a spacesuit waves, stars twinkle, and a fish floats by.",
            "A singing fridge wears a hat beside a dancing mailbox, a lamp, a snowman, a bike, and a tiny volcano.",
            "A dinosaur skateboards past traffic cones while a cloud rains confetti, a banana and a fish clap, and a snail holds a flag.",
        ],
        7: [
            "A banana rides a unicycle past a toaster, a sleeping cow, a floating balloon, a dancing lamp, and a juggling octopus.",
            "A giant chicken in sunglasses buys ice cream from a robot on a city street while a pigeon takes a photo, a dog plays drums, and a cactus sings.",
            "A pizza with wings chases a spoon past the moon while a cat in a spacesuit waves, stars twinkle, a fish floats by, and a rocket made of cheese launches.",
            "A singing fridge wears a hat beside a dancing mailbox, a lamp, a snowman, a bike, a tiny volcano, and a floating sock.",
            "A dinosaur skateboards past traffic cones while a cloud rains confetti, a banana and a fish clap, a snail holds a flag, and a clock flies by.",
        ],
    },
}


def _clamp_artist_count(artist_count: int) -> int:
    """Keep the team size inside the supported range instead of crashing."""
    return max(MIN_ARTISTS, min(MAX_ARTISTS, artist_count))


def pick_story_for_round(
    category: RoomCategory,
    artist_count: int,
    used_sentences: set[str] | None = None,
) -> str:
    """Return one sentence for this round.

    Order of preference:
      1. An unused sentence from the room's category sized for this team.
      2. An unused sentence of the same size from any other category.
      3. Any sentence from the room's category and size (everything was used,
         so repeats are allowed as a last resort).
    """
    count = _clamp_artist_count(artist_count)
    used = used_sentences or set()

    own_buckets = STORIES_BY_CATEGORY.get(
        category,
        STORIES_BY_CATEGORY[RoomCategory.COMEDY],
    )
    own_pool = own_buckets.get(count, [])

    candidates = [s for s in own_pool if s not in used]

    if not candidates:
        for other_category, buckets in STORIES_BY_CATEGORY.items():
            if other_category == category:
                continue
            candidates.extend(s for s in buckets.get(count, []) if s not in used)

    if not candidates:
        candidates = own_pool or STORIES_BY_CATEGORY[RoomCategory.COMEDY][count]

    return random.choice(candidates)


def validate_story_bank(min_per_bucket: int = 5) -> list[str]:
    """Return a list of problems with the story bank (empty list = all good).

    Call this from a unit test so a typo never reaches players.
    """
    errors: list[str] = []
    seen: dict[str, str] = {}

    for category, buckets in STORIES_BY_CATEGORY.items():
        for count in range(MIN_ARTISTS, MAX_ARTISTS + 1):
            sentences = buckets.get(count, [])
            where = f"{category.name}[{count}]"

            if len(sentences) < min_per_bucket:
                errors.append(
                    f"{where} has {len(sentences)} sentences, needs {min_per_bucket}"
                )

            for sentence in sentences:
                if not sentence.endswith("."):
                    errors.append(f"{where} missing final period: {sentence}")
                if sentence in seen:
                    errors.append(f"{where} duplicates {seen[sentence]}: {sentence}")
                seen[sentence] = where

    return errors
