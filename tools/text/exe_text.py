"""English for PM3.EXE strings that move (tools/build.py packs them into the old strings' bytes and repoints their
pointer words). Each run: (start, end, [(pointer word, Japanese address, Japanese, English)]). Descriptions are shown
two lines high in the Triangle help window (schedule grids, shop): build.py word-wraps them to DESC_PX.
The Japanese is not kept here: Was(bytes, sha1) says what must be at the address before it is overwritten.
"""

import hashlib
from typing import NamedTuple


class Was(NamedTuple):
    size: int  # the original string's length in bytes
    sha1: str  # the first 10 hex digits

    def at(self, data: bytes, off: int) -> bool:
        return hashlib.sha1(data[off:off + self.size]).hexdigest().startswith(self.sha1)

DESC_PX = 222  # the help window breaks an ASCII line itself past 222 px (226 broke)

# Activity names and help (table at 8009FA28, 16 bytes per activity: place, name, ..., help), and the reasons a
# schedule changed (8009FD04..1C)
ACTIVITIES = (0x80041F3C, 0x800424A4, [
    (0x8009FBBC, 0x80041F3C, Was(52, '2d9b2731b6'),
     "A family sightseeing trip. I'll mind the house, I suppose."),
    (0x8009FBB8, 0x80041F74, Was(8, '9700a892a3'), 'Vacation'),
    (0x8009FBAC, 0x80041F80, Was(58, '4eae81c607'),
     'Stay at the clinic until she is well. This costs money.'),
    (0x8009FB9C, 0x80041FBC, Was(50, '2e09428a72'),
     'Rest at home until she is well. It costs nothing.'),
    (0x8009FB98, 0x80041FF0, Was(10, '7b75eb9629'), 'Rest'),
    (0x8009FB8C, 0x80041FFC, Was(42, 'a4e8dcec7c'),
     "Let her do as she likes. She'll be fine... probably."),
    (0x8009FB88, 0x80042028, Was(8, '626f6a9d23'), 'Free Time'),
    (0x8009FB7C, 0x80042034, Was(42, '3c417b20d4'),
     'Keep the customers company at the tavern. Is that wise?'),
    (0x8009FB78, 0x80042060, Was(8, '537e64dfc1'), 'Hostess'),
    (0x8009FB6C, 0x8004206C, Was(32, '4546eab35c'), 'Waiting tables at the town tavern.'),
    (0x8009FB5C, 0x80042090, Was(26, '68bb0d8b85'), 'Cleaning and cooking at home.'),
    (0x8009FB58, 0x800420AC, Was(10, 'd8f4ecdbfd'), 'Housework'),
    (0x8009FB4C, 0x800420B8, Was(52, '96e3b4b535'),
     'Throwing drunks and crooks out of the tavern. Risky?'),
    (0x8009FB3C, 0x800420F0, Was(48, '2b1f5f33c2'),
     "Maid work at the King's palace. Will she meet the Prince?"),
    (0x8009FB2C, 0x80042124, Was(38, 'ab5db636a2'), 'Looking after little children at the nursery.'),
    (0x8009FB1C, 0x8004214C, Was(36, '0136a2b90f'), "Teaching a noble family's children at their manor."),
    (0x8009FB18, 0x80042174, Was(8, '8a7d67b860'), 'Tutor'),
    (0x8009FB0C, 0x80042180, Was(44, '6925cd71d0'),
     "Working on a building site as a carpenter's apprentice."),
    (0x8009FAFC, 0x800421B0, Was(52, '0df2054e5a'),
     'Heavy work in the mine alongside the miners. Sounds tough.'),
    (0x8009FAEC, 0x800421E8, Was(46, '2459b4506c'), "Cleaning and cooking at a rich noble's manor."),
    (0x8009FADC, 0x80042218, Was(30, '35aca2d695'), 'Minding a stall at the market.'),
    (0x8009FACC, 0x80042238, Was(48, '93601d8655'),
     'Farm work: growing vegetables and tending the animals.'),
    (0x8009FABC, 0x8004226C, Was(34, '1a853fbd4e'), "Well, think of it as a diet class."),
    (0x8009FAB8, 0x80042290, Was(8, 'a1b1fb7f2f'), 'Fasting'),
    (0x8009FAAC, 0x8004229C, Was(32, '40042e68b9'), 'Learning morals at the church.'),
    (0x8009FA8C, 0x800422C0, Was(48, 'bb1b5dcee9'),
     'Old-fashioned manners are part of being a lady.'),
    (0x8009FA88, 0x800422F4, Was(10, '4771b582ea'), 'Etiquette'),
    (0x8009FA7C, 0x80042300, Was(34, 'dbb1f31923'), 'Learning to paint, to refine her artistic taste.'),
    (0x8009FA78, 0x80042324, Was(8, '616b582550'), 'Painting'),
    (0x8009FA6C, 0x80042330, Was(36, '09a4f40b72'), 'Learning to sing and play, to refine her senses.'),
    (0x8009FA68, 0x80042358, Was(8, '9520ddbaca'), 'Music'),
    (0x8009FA5C, 0x80042364, Was(32, '6dc46aebb2'), 'Learning to cook, to make her a homely girl.'),
    (0x8009FA58, 0x80042388, Was(8, 'fa3495cb2f'), 'Cooking'),
    (0x8009FA4C, 0x80042394, Was(34, '67ff029f10'), 'Learning to dance, to make her a fine lady.'),
    (0x8009FA48, 0x800423B8, Was(10, 'dc289dd120'), 'Dance'),
    (0x8009FA3C, 0x800423C4, Was(36, '178afa2db0'), 'Sword training for body and mind.'),
    (0x8009FA38, 0x800423EC, Was(8, '79eee554c0'), 'Martial Arts'),
    (0x8009FA2C, 0x800423F8, Was(40, '56dc47065b'),
     'School, for knowledge and getting along with others.'),
    # reasons, printed into REASON_FORMATS below
    (0x8009FD18, 0x80042424, Was(16, 'b597d6103b'), 'no money'),
    (0x8009FD14, 0x80042438, Was(12, '702b237ab7'), 'she asked'),
    (0x8009FD10, 0x80042448, Was(20, '5def819a0d'), 'she nursed the kitten'),
    (0x8009FD0C, 0x80042460, Was(20, '26b3e9b983'), 'she got better'),
    (0x8009FD08, 0x80042478, Was(18, '6e047c0799'), 'she fell ill'),
    (0x8009FD04, 0x8004248C, Was(22, '08cfcdb7a9'), 'the employer said no'),
])
# 8009FD1C points at the employer reason too
EXTRA_POINTERS = {0x8009FD1C: 0x8004248C}

# in place (lui/addiu references): activity, reason[, new activity]
REASON_FORMATS = {
    0x800424D8: (Was(40, '202e3134a0'), '%s: %s,\nso she idled about.'),
    0x80042504: (Was(34, 'b67761188c'), '%s: %s,\nso %s instead.'),
}

# Item help (shop, wardrobe): tables at 8009FD44.. and 800A026C.., 0x2C bytes per item
ITEMS = (0x80042564, 0x80042988, [
    (0x800A052C, 0x80042564, Was(26, '1a8a7c377c'), 'Cool clothes, a hit with delinquent girls.'),
    (0x800A0500, 0x80042580, Was(42, '7ffc61cfc6'),
     'Imported from a faraway cat kingdom.'),
    (0x800A04D4, 0x800425AC, Was(40, 'e0de54b6b7'), 'Thick cloth made for winter. Nice and warm!'),
    (0x800A04A8, 0x800425D8, Was(26, '60970d2c4c'), 'Light cloth made for summer.'),
    (0x800A047C, 0x800425F4, Was(45, '46c06b7bbf'),
     'The clothes she started with. They suit any season.'),
    (0x800A0450, 0x80042624, Was(36, '0e9a6cc006'),
     'The three-pronged blade of the war god of the north.'),
    (0x800A0424, 0x8004264C, Was(38, '5026c8270e'), 'A bewitching perfume loved by the goddess of beauty.'),
    (0x800A03F8, 0x80042674, Was(58, '17a100ff08'),
     'A sweet made of songs the wind carried to faery ears.'),
    (0x800A03CC, 0x800426B0, Was(32, '69d7e56976'), 'A comb cherished by the kind-hearted goddess.'),
    (0x800A03A0, 0x800426D4, Was(40, 'b868053f3c'),
     "Spring water where the Forest King's soul sleeps."),
    (0x800A0374, 0x80042700, Was(54, '8f1b758969'),
     'The legendary seed of law and order. (Edible)'),
    (0x800A0348, 0x80042738, Was(54, '15c4797377'),
     "Fruit of the Tree of Glory on an ancient queen's grave."),
    (0x800A031C, 0x80042770, Was(36, '335a664636'), 'The legendary fruit that gave mankind wisdom.'),
    (0x800A02F0, 0x80042798, Was(48, '0006fe9c5a'),
     'A tonic the Faery Queen made from enchanted morning dew.'),
    (0x800A02C4, 0x800427CC, Was(46, 'c576778213'), 'A suit modelled on the legendary bunny faery.'),
    (0x800A0298, 0x800427FC, Was(40, '8583f1d081'), 'The alluring dress of a southern diva.'),
    (0x800A026C, 0x80042828, Was(58, '6ad7b18522'),
     'A strange suit by an underworld designer.'),
    (0x8009FE78, 0x80042864, Was(37, '73b8d9c816'), 'No money, but a heart of gold. Big smile!'),
    (0x8009FE4C, 0x8004288C, Was(22, '2f7e0b7520'), 'Stylish clothes for going out.'),
    (0x8009FE20, 0x800428A4, Was(46, '8a20a47b69'),
     'Dressed in this, she becomes a graceful lady.'),
    (0x8009FDF4, 0x800428D4, Was(38, '1e27056bc0'), 'Sporty, boyish clothes.'),
    (0x8009FDC8, 0x800428FC, Was(40, '30ac468703'), 'A feast so good it melts in your mouth.'),
    (0x8009FD9C, 0x80042928, Was(26, 'd2cb38c891'), 'A bunch of lovely seasonal flowers.'),
    (0x8009FD70, 0x80042944, Was(34, '0634c427ca'), 'A book of romantic poems.'),
    (0x8009FD44, 0x80042968, Was(28, '6ffa191bc1'), 'A cute teddy bear.'),
])

# Activity places (the same table): the job and lesson pictures' words
PLACES = (0x800A88E4, 0x800A8944, [
    (0x8009FBA8, 0x800A88E4, Was(4, 'a0cfb7c6da'), 'Hospital'),
    (0x8009FB68, 0x800A88EC, Was(4, '7cac69c56c'), 'Tavern'),
    (0x8009FB48, 0x800A88F4, Was(6, '3f22ad321c'), 'Bodyguard'),
    (0x8009FB38, 0x800A88FC, Was(4, '084014a6ad'), 'Palace'),
    (0x8009FB28, 0x800A8904, Was(6, 'e563913c56'), 'Babysitter'),
    (0x8009FB08, 0x800A890C, Was(4, '17793b2ce2'), 'Carpenter'),
    (0x8009FAF8, 0x800A8914, Was(4, 'c92f082691'), 'Mine'),
    (0x8009FAE8, 0x800A891C, Was(6, '1400ec8578'), 'Maid'),
    (0x8009FAD8, 0x800A8924, Was(4, '05a6c2a704'), 'Market'),
    (0x8009FAC8, 0x800A892C, Was(4, '2e5888e66e'), 'Farm'),
    (0x8009FAA8, 0x800A8934, Was(4, '42028d3629'), 'Church'),
    (0x8009FA28, 0x800A893C, Was(4, '21f9163558'), 'Studies'),
])
