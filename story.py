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
        (
            None,
            "He's the type of guy that can tell what's wrong with an engine by listening to it for four seconds.",
        ),
        (None, "Though, he is not the type of guy to understand basic social cues."),
        (None, "Then, on one ordinary morning, the world was thrown into chaos."),
        (
            None,
            "It started with a single sedan outside a convenience store. There was a flash of light, sounds of confusion, and then a girl was standing where the car used to be, with big anime eyes that sparkled like headlights.",
        ),
        (
            None,
            "By lunchtime it was happening everywhere. Hatchbacks, trucks, minivans. Car after car was turning into an anime girl, and nobody could say why.",
        ),
        (
            None,
            "Cities ground to a halt. Governments called emergency meetings. Each emergency meetng ended with one verdict: to have another meeting.",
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
            "This is the story of his ridiculous attempts to build that harem, and of the girls who slowly realize they have been claimed by the world's most insufferable husband.",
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
            "The race is a mess. {name} wins by a single bumper, and only because the Subaru brakes for a squirrel.",
        ),
        ("SB", "I... I lost..."),
        ("SB", "There was a squirrel in the road, though."),
        ("MC", "Well, well, well. Looks like someone's got a new husband."),
        ("SB", "I-I guess... but please don't expect me to be any good at this..."),
        ("MC", "Don't worry. I'm not very good at it either."),
        ("SB", "THAT DOESN'T MAKE ME FEEL BETTER!"),
        ("SB", "Best of three?"),
        ("MC", "That's not how the Winner's Claim works."),
        ("SB", "...Okay, but best of three though."),
        (
            None,
            "A tiny orange engine light is blinking under her collar. She keeps covering it with her hand.",
        ),
        ("MC", "Your check engine light's on."),
        ("SB", "Oh... it's nothing. I didn't want to bother anyone."),
        ("MC", "Loose gas cap. Hold still."),
        (None, "The light goes out."),
        ("SB", "...Nobody's ever noticed that before."),
        ("MC", "Anyway. You're still my wife."),
        (None, "The Winner's Claim takes hold, and the Subaru reluctantly joins {name}'s party."),
    ],
}

SCENES["xj_intro"] = {
    "bg": "bg_gas_station_vn.jpg",
    "music": "vn_xj",
    "cast": ["MC", "SB", "XJ"],
    "lines": [
        (
            None,
            "A few hours later, {name} and the Subaru pull into a Rutters gas station for some food because his daily caloric intake is 80,000. That's where they spot her: an XJ Cherokee, filling up at the pump.",
        ),
        (
            None,
            "She looks tough, blunt, and thoroughly unwilling to be bothered. All she wants is to pump her gas in peace.",
        ),
        (None, "{name}, being the gentleman that he is, immediately goes over to bother her."),
        ("MC", "Hey, babe."),
        ("XJ", "Ew. You're like forty."),
        ("MC", "Thirty-nine. I'm in the peak male condition."),
        ("XJ", "I'm a 2001 and I still start every morning. What's your excuse?"),
        ("MC", "My excuse is I'm in my prime. And you're looking mighty fine yourself, if I may say."),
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
    "music": "vn_xj",
    "cast": ["MC", "SB", "XJ"],
    "lines": [
        (
            None,
            "The XJ loses when her fuel door pops open at the worst possible moment. {name} takes full credit for the win.",
        ),
        ("XJ", "You have got to be KIDDING me."),
        ("XJ", "That stupid fuel door. It's done that since 2004."),
        ("MC", "I'll get you fixed up later okay?"),
        ("XJ", "Why would I let a freak like you fix me?!"),
        ("XJ", "Ok... Fine. I'll accept your help, but it's not like I'm thankful or anything!'"),
        ("MC", "Looks like somebody's got a new husband!"),
        ("XJ", "Don't remind me."),
        ("MC", "Aw, come on. You can at least pretend to be happy."),
        ("XJ", "I'd rather be a cybertruck. (<== self-harm)"),
        ("SB", "U-um... please don't hurt yourself."),
        ("XJ", "..."),
        ("XJ", "Who are you?"),
        ("SB", "His other wife..."),
        ("XJ", "Ugh."),
        (
            None,
            "The Winner's Claim settles over the XJ like a heavy blanket. She joins the group, and refuses to speak to anyone.",
        ),
    ],
}

SCENES["cruiser_intro"] = {
    "bg": "bg_outside_cop_chase_vn.jpg",
    "music": "vn_cruiser",
    "cast": ["MC", "SB", "XJ"],
    "lines": [
        (
            None,
            "The sun is setting. {name}, the Subaru and the XJ are finally heading home. The girls are chatting about their newfound lives. The day is finally starting to feel peaceful.",
        ),
        (None, "Then a blaring siren cuts through the air.", None, "police_siren"),
        (
            None,
            "Flashing lights fill the sky. A police cruiser has locked onto the group, looking furious. Any sane man would be worried about getting arrested.",
        ),
        (None, "{name} is thinking about how she would look in his collection."),
        ("MC", "Darn! The cops are on our hindlights!"),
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
        ("SB", "W-what do we do?"),
        ("XJ", "Let me do the talking."),
        ("SB", "Will you be nice?"),
        ("XJ", "No. But I'll be loud."),
        (None, "The cruiser roars up alongside them, siren wailing.", ["MC", "SB", "XJ", "CR"]),
        (
            "CR",
            "PULL OVER! You're being detained for illegal racing, reckless driving, and disturbing the peace!",
        ),
        ("MC", "Disturbing the peace? That's a bit harsh."),
        ("CR", "You've been making crappy car puns for the past six miles."),
        ("MC", "Not my fault I'm a comedic genius."),
        ("XJ", "You are actually insufferable."),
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
    "music": "vn_cruiser",
    "cast": ["MC", "SB", "XJ", "CR"],
    "lines": [
        (
            None,
            "The battle that follows takes out a guardrail, two mailboxes, and a decorative fountain. When the smoke clears, the police cruiser is the one on the ground.",
        ),
        ("CR", "I... I can't believe I lost..."),
        ("MC", "Well, well, well. Looks like someone's got a new-"),
        (None, "{name} catches himself mid-sentence, for what may be the first time in his life."),
        ("MC", "Actually... I'll save it for later. Are you OK?"),
        ("XJ", "Wow. Personal growth."),
        ("SB", "I'm proud of you..."),
        (None, "The cruisers stomach growls."),
        ("MC", "There's a Rutters up the road."),
        ("CR", "Do they have good hotdogs?"),
        ("MC", "They're okay. Do you want to go back and get some?'"),
        ("CR", "That would be nice, but don't think I'm not going to arrest you!"),
        ("MC", "There it is."),
        ("MC", "*coughs*"),
        ("MC", "You know... I spent all this time trying to collect you guys."),
        ("XJ", "Yeah. We can tell."),
        ("MC", "But how do you feel about this?"),
        ("XJ", "Are you having a character arc?"),
        ("MC", "I think I'm having a heart attack."),
        ("SB", "P-please don't!"),
    ],
}

SCENES["ending"] = {
    "bg": "bg_vn_garage.jpg",
    "music": "ending",
    "tykes": True,
    "cast": ["MC", "SB", "XJ", "CR"],
    "lines": [
        (None, "Some time later, the whole group has settled into a garage as a family."),
        (None, "The garage door is wide open. It has been for weeks."),
        (
            None,
            "The Subaru is chatting happily with the cruiser, who has started taking lunch breaks. Nearby, the XJ is arguing with {name} about something completely unimportant.",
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
        ("SB", "Um... {name}? I think the Claim might have-"),
        ("XJ", "Subaru."),
        ("SB", "...Never mind."),
        ("MC", "What?"),
        ("CR", "Nothing. Go on."),
        ("XJ", "Fuel door hasn't popped open in a month, by the way."),
        ("MC", "Huh. Weird."),
        ("XJ", "Yeah. Weird."),
        ("XJ", "I love you."),
        ("CR", "We love you."),
        ("SB", "Yes..."),
        ("MC", "..."),
        ("MC", "I love you too."),
        ("XJ", "Can you go shower now?"),
    ],
}

CRUISER_FIGHT_SCRIPT = [
    (
        "say",
        None,
        "The cruiser is far stronger than the previous girls. {name} got whooped.",
    ),
    ("do", "fall"),
    ("say", None, "And now, {name} is face-down on the asphalt."),
    ("say", "MC", "AAAAAAGHHH!!!"),
    ("say", None, "He tries to push himself up. His arms are trembling."),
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
