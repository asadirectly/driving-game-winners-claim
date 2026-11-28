from __future__ import annotations

NAMES = {
    "MC": "MC",
    "SB": "Subaru",
    "XJ": "XJ",
    "CR": "Cruiser",
}

player = {"name": "MC"}


def speaker_name(speaker: str):
    if speaker == "MC":
        return player["name"]
    return NAMES[speaker]


def fill_name(text: str):
    return text.replace("{name}", player["name"])


SPRITES = {
    "MC": "mc_vn.png",
    "SB": "SB_vn.png",
    "XJ": "XJ_vn.png",
    "CR": "CR_vn.png",
}

SCENES = {}

SCENES["prologue"] = {
    "bg": "bg_prologue_vn.jpg",
    "music": "prologue",
    "cast": [],
    "lines": [
        (
            None,
            "{name} is thirty-nine years old, divorced, and employed in a cubicle that permanently smells like microwaved fish.",
        ),
        (None, "He has no friends and no love life. He has roughly the charisma of a damp office chair."),
        (
            None,
            "What he does have are two passions: cars, and anime. He considers both far better company than people.",
        ),
        (None, "Then, on one ordinary morning, the world was thrown into chaos."),
        (
            None,
            "It started with a single sedan outside a convenience store. There was a flash of light, sounds of confusion, and then a girl with sparkly eyes like headlights were standing where the car used to be.",
        ),
        (
            None,
            "By lunchtime it was happening everywhere. Hatchbacks, trucks, minivans. Car after car was turning into an anime girl, and nobody could say why.",
        ),
        (
            None,
            "Cities ground to a halt. Governments called emergency meetings. Everyone demanded answers, but nobody had any.",
        ),
        (
            None,
            "A few days later, the strangest part came out. The car-girls could race, and their races were not like normal races.",
        ),
        (
            None,
            "They were high-stakes illegal street races, where the loser is bound to the winner as their spouse, by a mysterious force the internet named the Winner's Claim.",
        ),
        (None, "Most people saw a terrifying new danger. But {name} saw the opportunity of a lifetime."),
        (None, "A collection of car waifus. The ultimate harem. All he had to do was win a few races."),
        (
            None,
            "So he took the day off work, packed a bag, and set out to challenge every car-girl he could find.",
        ),
        (None, "It did not occur to him, not even once, that he is incredibly repulsive and creepy."),
        (
            None,
            "This is the story of his ridiculous attempts to build that harem, and of the girls who slowly realize they have been claimed by the worlds most insufferable husband.",
        ),
    ],
}

SCENES["subaru_intro"] = {
    "bg": "bg_tokyo_vn.jpg",
    "music": "vn",
    "cast": ["MC", "SB"],
    "lines": [
        (
            None,
            "The first car-girl {name} finds is standing alone in the middle of the city, staring at her own hands like they belong to someone else.",
        ),
        (
            None,
            "She's a Subaru: cute, painfully shy, and clearly overwhelmed by the fact that she suddenly has legs. Any reasonable person would give her space. {name} walks straight up to her, because personal boundaries have never once occurred to him.",
        ),
        ("MC", "Is that a car girl?"),
        ("SB", "W-Who?? Me...?"),
        ("MC", "Yes, you."),
        ("SB", "M-maybe... What's it to you?"),
        ("MC", "Be my wife."),
        ("SB", "UUHH... WHAT?! B-b-b-b-b-b-but we..."),
        (
            None,
            "She freezes solid. The silence stretches on for a full forty seconds, long enough for a pigeon to land nearby, look at them both, and leave.",
        ),
        ("MC", "..."),
        ("SB", "..."),
        ("MC", "You buffering?"),
        ("SB", "I'M THINKING!"),
        ("MC", "Race me already."),
        ("SB", "B-but... You know what happens when someone loses! The loser has to submit to the winner!"),
        ("SB", "AND BE THEIR WIFE!!! AAAAA! I'M NOT READY! I've never even spoken to a guy until now!?!?!"),
        ("MC", "You've never spoken to a guy?"),
        ("SB", "N-no..."),
        ("MC", "Oh really? Perfect. :)"),
        (None, "{name} grins deviously."),
        ("SB", "W-WAIT! THAT'S NOT WHAT I-"),
        (None, "Before she can finish protesting, the race is on."),
    ],
}

SCENES["subaru_outcome"] = {
    "bg": "bg_tokyo_vn.jpg",
    "music": "vn",
    "cast": ["MC", "SB"],
    "lines": [
        (
            None,
            "The race is far more dramatic than it needed to be. In the end, {name} wins through a frankly embarrassing amount of luck.",
        ),
        ("SB", "I... I lost..."),
        ("MC", "Well, well, well. Looks like someone's got a new husband."),
        ("SB", "I-I guess... but please don't expect me to be any good at this..."),
        ("MC", "Don't worry. I'm not very good at it either."),
        ("SB", "THAT DOESN'T MAKE ME FEEL BETTER!"),
        (None, "The Winner's Claim takes hold, and the Subaru reluctantly joins {name}'s party."),
    ],
}

SCENES["xj_intro"] = {
    "bg": "bg_gas_station_vn.jpg",
    "music": "vn",
    "cast": ["MC", "SB", "XJ"],
    "lines": [
        (
            None,
            "A few hours later, {name} and the Subaru pull into a Rutters gas station to refuel. That's where they spot her: an XJ Cherokee, filling up at the next pump.",
        ),
        (
            None,
            "She looks tough, blunt, and thoroughly unwilling to be bothered. All she wants is to pump her gas in peace.",
        ),
        (None, "{name}, being the gentleman that he is, immediately goes over to bother her."),
        ("MC", "Hey, babe."),
        ("XJ", "Ew. You're like forty."),
        ("MC", "Thirty-nine. I'm in the peak male condition."),
        ("XJ", "You're past your expiration date."),
        ("MC", "I'm in my prime. And you're looking mighty fine yourself, if I may say."),
        ("XJ", "No, you may not. What the hell is your problem?"),
        ("MC", "Come on, baby. I know how you truly feel. Stop being a tsundere."),
        ("XJ", "I'm going to introduce your kneecaps to each other."),
        ("MC", "Sounds like a date."),
        ("XJ", "Do you wanna die forever..."),
        ("XJ", "...or just for two days?"),
        ("MC", "Is that a yes?"),
        ("XJ", "That's a warning."),
        (None, "{name} looks her up and down, in a way that should get him put on a government watchlist."),
        ("MC", "So, what do you say? Race me."),
        ("XJ", "I'm literally getting gas."),
        ("MC", "Scared?"),
        ("XJ", "Are you always this annoying?"),
        ("MC", "I'll take that as a yes. To my challenge of racing. I'm not annoying."),
        ("MC", "Just sexy."),
        ("XJ", "I swear to god..."),
    ],
}

SCENES["xj_outcome"] = {
    "bg": "bg_gas_station_vn.jpg",
    "music": "vn",
    "cast": ["MC", "SB", "XJ"],
    "lines": [
        (None, "Another ridiculous race. Another undeserved victory for {name}."),
        ("XJ", "You have got to be KIDDING me."),
        ("MC", "Looks like somebody's got a new husband!"),
        ("XJ", "Don't remind me."),
        ("MC", "Aw, come on. You can at least pretend to be happy."),
        ("XJ", "I'd rather be a cybertruck."),
        ("SB", "U-um... please don't hurt yourself."),
        ("XJ", "..."),
        ("XJ", "Who are you?"),
        (
            None,
            "The Winner's Claim settles over the XJ like a heavy blanket. She joins the group, but she makes it abundantly clear that she isn't happy about it.",
        ),
    ],
}

SCENES["cruiser_intro"] = {
    "bg": "bg_outside_cop_chase_vn.jpg",
    "music": "vn",
    "cast": ["MC", "SB", "XJ"],
    "lines": [
        (
            None,
            "The sun is setting. {name}, the Subaru and the XJ are finally heading home, the girls are chatting about their newfound lives while sitting in the back seats. For once, the day feels peaceful.",
        ),
        (None, "Then a blairing siren cuts through the air.", None, "police_siren"),
        (
            None,
            "Flashing lights fill the rear window. A police cruiser has locked onto the group, looking furious. Any sane man would be worried about getting arrested.",
        ),
        (None, "{name} is thinking about how she would look in his collection."),
        ("MC", "$#!7. The cops are on our hindlights!"),
        ("MC", "Get it? Because you guys are cars."),
        ("MC", "..."),
        ("MC", "Am I muted?"),
        ("XJ", "You're just unfunny."),
        ("SB", "Hey... I giggled a little. B-be nice!!!"),
        ("XJ", "That's because you have low standards."),
        ("SB", "I DO NOT!"),
        ("MC", "..."),
        ("MC", "What were we talking about again?"),
        ("XJ", "THE. POLICE."),
        ("MC", "Oh. Right."),
        (None, "The cruiser roars up alongside them, siren wailing.", ["MC", "SB", "XJ", "CR"]),
        (
            "CR",
            "PULL OVER! You're being detained for illegal racing, reckless driving, and disturbing the peace!",
        ),
        ("MC", "Disturbing the peace? That's a bit harsh."),
        ("CR", "You've been making crappy car puns for the past six miles, you weird car liking freak."),
        ("MC", "It's called comedy."),
        ("XJ", "Oh my god you are actually INSUFFERABLE."),
        ("MC", "Well, I guess there's only one thing left to do."),
        ("SB", "P-please don't say something stupid..."),
        (
            "MC",
            "Officer, you're clearly stalking me, and I respect the hustle! If you wanna be my 3rd wife, you can ask nicely.",
        ),
        (
            "CR",
            "I'm chasing you because you're a danger on the road, sir. Also, I need you to never say that sentence to anyone ever again.",
        ),
    ],
}

SCENES["cruiser_outcome"] = {
    "bg": "bg_outside_cop_chase_vn.jpg",
    "music": "vn",
    "cast": ["MC", "SB", "XJ", "CR"],
    "lines": [
        (
            None,
            "The battle that follows is absurd, explosive, and wildly over the top. When the smoke clears, the police cruiser is the one on the ground.",
        ),
        ("CR", "I... I can't believe I lost..."),
        ("MC", "Well, well, well. Looks like someone's got a new-"),
        (None, "{name} catches himself mid-sentence, for what may be the first time in his life."),
        ("MC", "Actually... I'll save it for later. Are you OK?"),
        ("XJ", "Wow. Personal growth."),
        ("SB", "I'm proud of you..."),
        ("CR", "You're all still under arrest."),
        ("MC", "There it is."),
        ("MC", "*coughs*"),
        ("MC", "You know... I spent all this time trying to collect you guys."),
        ("XJ", "Yeah. We noticed."),
        ("MC", "But maybe I don't need to own anyone."),
        ("XJ", "Are you having a character arc?"),
        ("MC", "I think I'm having a heart attack."),
        ("SB", "P-please don't!"),
    ],
}

SCENES["ending"] = {
    "bg": "bg_vn_garage.jpg",
    "music": None,
    "tykes": True,
    "cast": ["MC", "SB", "XJ", "CR"],
    "lines": [
        (None, "Some time later, the whole group has settled into a garage, finally settling in as family."),
        (
            None,
            "The Subaru is chatting happily with the cruiser. Nearby, the XJ is arguing with {name} about something completely unimportant.",
        ),
        (
            None,
            "And scattered across the floor is a whole crowd of tiny, baby sized car creatures, rolling around and honking at nothing.",
        ),
        ("MC", "So... what exactly are these things?"),
        ("XJ", "Little tykes. They're the byproduct of our intense-"),
        ("SB", "DON'T SAY IT OUTLOUD!!!"),
        (None, "One of the tiny cars rolls up to {name} and lets out a little honk.", None, "honk"),
        ("MC", "It likes me."),
        ("XJ", "It probably thinks you're a parking space."),
        ("MC", "That's the nicest thing anyone's ever said to me."),
        (
            None,
            "Then the rest join in, until the whole garage is honking. {name} looks around at his bizarre, loud, impossible new family.",
            None,
            "honk",
        ),
        ("MC", "You know... I think I'm finally happy."),
        ("XJ", "I love you."),
        ("CR", "We love you."),
        ("SB", "Yes..."),
        ("MC", "..."),
        ("MC", "I love you too."),
        ("XJ", "Can you go shower now?"),
        ("MC", "I want a divorce."),
        ("SB", "YOU CAN'T SAY THAT!"),
    ],
}

CRUISER_FIGHT_SCRIPT = [
    (
        "say",
        None,
        "The cruiser is far stronger than the {name} previous girls. He got whooped.",
    ),
    ("do", "fall"),
    ("say", None, "And now, {name} is face-down on the asphalt."),
    ("say", "MC", "AAAAAAGHHH!!!"),
    ("say", None, "He tries to push himself up. His arms are tembling."),
    ("say", "MC", "This... may be the end of my run..."),
    ("say", "SB", "NO! Please, get up!"),
    ("say", "XJ", "Don't you dare die! I haven't even gotten my rematch!"),
    ("say", "MC", "You... actually care about me?"),
    ("say", "XJ", "Don't make it weird."),
    ("say", "SB", "W-we're a team now, right...?"),
    (
        "say",
        None,
        "The girls rush to his side. They begin to glow, and the air fills with anime energy.",
    ),
    ("do", "girls_arrive"),
    ("say", "MC", "What's... happening?"),
    ("say", "SB", "I don't know... but I think we can help!"),
    ("say", "XJ", "Well, what are you waiting for? GET UP!"),
    ("say", None, "{name} slowly gets to his feet. A sickly green shine begins to creep over him."),
    ("do", "stand_up"),
    ("say", "MC", "Then..."),
    ("say", "MC", "LEND ME YOUR POWERRRRR! (But in Japanese)"),
    (
        "say",
        None,
        "The girls' energy pours into him. {name}'s hair stands on end, and when the light fades, he has transcended.",
    ),
    ("do", "merge"),
    (
        "say",
        "CR",
        "WHAT IS THAT?! DUDE WEAR DEODORANT!! YOU ACTUALLY SMELL SO BAD OH MY GOD I THINK I'M GONNA-",
    ),
    ("say", "CR", "*throws up*"),
    ("say", "MC", "It's called... Aura."),
    ("say", None, "The real fight begins."),
]
