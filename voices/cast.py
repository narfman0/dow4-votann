"""Who speaks how. A voice is a written description (no real person is imitated); speak.py turns it into one reference clip per
mood and speaks every line of lines.json with that clip.

"voice"  the person: age, pitch, accent, manner
"f0"     pitch the calm clip should have, in Hz; speak.py keeps the take that comes closest, so that the voices stay apart
"moods"  calm / shout / hurt: (how it is spoken, the words of the clip). The words carry the acting: a clip of a tired man makes
         every line of that mood tired.
"events" moods that differ from MOOD below
"as"     take the clips of this other voice
"""

# which clip an event is spoken with
MOOD = {"selection": "calm", "move": "calm", "strategic_point_capture": "calm", "unit_complete": "calm", "join": "calm",
        "attack": "shout", "combat": "shout", "charge": "shout", "ability": "shout", "under_fire": "shout", "morale": "shout",
        "damage": "hurt", "die": "hurt"}

CAST = {
    "hearthkyn": {"f0": 125, "voice": "A sturdy man of about thirty-five with a plain, solid baritone voice and a Yorkshire Northern English accent. A miner turned soldier, practical, unhurried, natural film acting.", "moods": {
        "calm": ("He speaks matter-of-factly and briskly, ready for work.", "Right then. Lamps are lit, packs are on, and nobody has fallen down the shaft yet. Tell us where to dig."),
        "shout": ("He gives firm, urgent orders with a raised, chesty voice, low-pitched, without screaming.", "Keep together, all of you. Watch the left side! Load up, and give them another one!"),
        "hurt": ("He is wounded and speaks through clenched teeth, short of breath.", "I'm all right. It went in the side. Don't stop for me, keep the line where it is.")}},
    "salvager": {"f0": 165, "voice": "A small wiry man of about forty-five with a thin, nasal, raspy, high-pitched tenor voice and a quick Glasgow Scottish accent. A cheeky scrap dealer with very dry humour, natural film acting.", "moods": {
        "calm": ("He speaks quickly and slyly, amused with himself, deadpan.", "Now, I'm not saying it fell off a cart. I'm saying there was a cart, and now there's this. Lovely, isn't it?"),
        "shout": ("He calls out loudly and fast across the street, excited and cheeky, without screaming.", "Quick, quick, grab the other end! Never mind them, they can shout all they like! It's ours now!"),
        "hurt": ("He groans in pain, annoyed, voice strained.", "Oh, that's not good. That was my best side as well. Give me a minute, I'll be fine.")}},
    "rail": {"f0": 105, "events": {"attack": "calm", "under_fire": "calm"}, "voice": "A man of about forty with a soft, low, velvety voice close to the microphone and a gentle Welsh accent. A patient marksman who never raises his voice, intimate film acting.", "moods": {
        "calm": ("He speaks very quietly and slowly, almost a murmur, calm and exact.", "There is no need to rush it. You let the breath go out, you wait for the quiet, and then it is already over."),
        "shout": ("He raises his voice in alarm, tense and hurried, but still soft-spoken by nature.", "Move away from there! They have seen the rifle, they are coming up the slope! Quickly, now!"),
        "hurt": ("He whispers weakly, short of breath, in pain.", "It has gone right through, I think. How strange. I can hardly feel my hands at all.")}},
    "beserk": {"f0": 150, "voice": "A huge burly man of about forty with a deep, hoarse, rumbling bass-baritone voice and a Swedish accent in English. A half-mad miner who laughs at danger, low-pitched like a bear, theatrical film acting.", "moods": {
        "calm": ("He talks eagerly in a deep, rough, rumbling voice, grinning and chuckling, barely holding himself back.", "They told me the rock was too hard. So I hit it with my head, ha, and now there are two rocks. Come on, give me another one."),
        "shout": ("He roars from deep in his chest, low-pitched, hoarse and joyful, like a bear in a fight. He never screams.", "Come here! Come here, all of you! Ha ha! I will break every last one of you to pieces!"),
        "hurt": ("He growls in a very low, hoarse voice and chuckles through the pain, breathless.", "Ha! That one went deep! Good! Good, I am still here, do you hear me? Still here!")}},
    "hearthguard": {"f0": 75, "events": {"attack": "calm", "under_fire": "calm", "morale": "calm"}, "voice": "A very old man of about eighty with an extraordinarily low, dark, rumbling basso profondo voice, the lowest voice in the choir, and a slow Highland Scottish accent. An ancient proud guardsman in massive armour, cinematic film acting.", "moods": {
        "calm": ("He speaks slowly and heavily, with great pride and weight on each word.", "I was old when this hall was young. I have stood at its door through nine sieges. I am standing there still."),
        "shout": ("He raises his very low voice, slow, booming and terrible, deep in the chest. He does not scream.", "Stand where you are! You will not enter this hall! Not today, and not in a thousand years!"),
        "hurt": ("He speaks very low and hoarse, wounded, but with dignity.", "So. It has found the old wound. No matter. I will stay upright a little longer.")}},
    "thunderkyn": {"f0": 140, "voice": "A big, heavy, good-natured man of about fifty with a full, round, warm baritone voice and a Geordie Newcastle accent. A jolly heavy gunner with a full beard, natural film acting.", "moods": {
        "calm": ("He talks cheerfully in a full voice, relaxed and good-humoured.", "You'll have to say that again, pet. I've had my head next to this cannon since breakfast, and all I can hear is bells."),
        "shout": ("He calls out from the belly, joyful, over the noise of heavy guns. He does not scream.", "Hold on to something, lads. Here it comes! Now that was a big one. Load her up again!"),
        "hurt": ("He groans and calls for help in a low, strained voice, breathing heavily.", "It's my leg. The whole frame has come down on my leg. Give us a hand, lads, it's heavy.")}},
    "pioneer": {"f0": 230, "voice": "A woman of about thirty with a clear, cool, fairly low alto voice and a light Norwegian accent in English. A daring scout and test driver, quick, relaxed and ironic, natural film acting.", "moods": {
        "calm": ("She speaks quickly, cool and confident, with a dry smile, in her lower register.", "I went there and back twice while you were packing. The road is bad, the view is great, and nobody caught me."),
        "shout": ("She calls out firmly over an engine, sure of herself, voice raised but low and controlled.", "Hang on. Left, go left! They're right behind us, so keep it moving. Yes, that's it!"),
        "hurt": ("She speaks through clenched teeth, in pain, breathless and tense.", "I'm hit. It went through the arm, and the controls are not answering. I can't hold her straight.")}},
    "ironkin": {"f0": 115, "events": {e: "calm" for e in ("attack", "ability", "under_fire", "morale", "damage", "die")}, "voice": "A polite, level, synthetic male voice of no particular age, a robot butler with a neutral British accent. Precise, even rhythm, almost no melody, very dry humour, slightly mechanical.", "moods": {
        "calm": ("It speaks evenly, exactly and courteously, without emotion.", "Good morning. The ceiling has fallen in. I have taken the liberty of holding it up. Please finish your breakfast."),
        "shout": ("It speaks loudly and firmly, but still evenly and politely, like a public announcement.", "Attention, please. You are standing in the wrong place. I am now going to move you. This may hurt.")}},
    "vehicle": {"f0": 175, "voice": "A woman of about forty-five with a low, husky, smoky alto voice and a Lancashire Northern English accent. An experienced tank driver on the radio, crisp, calm and professional, natural film acting.", "moods": {
        "calm": ("She speaks short radio messages, clipped and relaxed.", "Control, this is the big lorry. We are past the bridge and still in one piece. Tell the cook we'll be late."),
        "shout": ("She calls out sharp, urgent orders to her crew over engine noise.", "Gunner, on the right, on the right! Good hit! Driver, back us up, and keep the front to them!"),
        "hurt": ("She speaks urgently and hoarsely in a low voice, coughing, while the cabin burns.", "We're hit, we're hit! I can't see for smoke! Get the hatch open, get everybody out!")}},
    "high_kahl": {"f0": 98, "voice": "A man of about sixty with a noble, warm, ringing baritone voice and a refined Edinburgh Scottish accent. A great and beloved king among miners, commanding and fatherly, cinematic film acting.", "moods": {
        "calm": ("He speaks with quiet authority, measured, warm and grave.", "I know the name of everyone who digs for me, and of everyone who died for me. Sit down. Tell me what you need."),
        "shout": ("He calls out to a whole army, ringing, inspiring and powerful.", "Look at them! They came to take our home from us! Now show them who lives here!"),
        "hurt": ("He speaks with effort, badly wounded, still commanding.", "Leave me. I can stand. Look after the others first, and close that gate behind you.")}},
    "grimnyr": {"f0": 200, "voice": "A very old woman of about ninety with a thin, cracked, creaking voice and a lilting Welsh accent. An ancient seer who hears the dead, eerie, wise and a little amused, cinematic film acting.", "moods": {
        "calm": ("She speaks slowly in a half whisper, mysterious, as if listening to somebody else.", "They told me your name before you were born, little one. They tell me many things. They are never in a hurry."),
        "shout": ("She calls up a storm in a cracked, fierce, low and commanding voice, not screaming.", "Rise up, all of you who sleep below! Hear me! Shake the mountain, and let them be afraid!"),
        "hurt": ("She gasps weakly, frail and in pain.", "Oh. Oh, that is cold. I did not think it would be so cold. Hold my hand, child.")}},
    "iron_master": {"f0": 88, "voice": "A stocky man of about sixty-five with a very rough, gravelly, low bass-baritone voice like grinding stones and a Black Country English accent. A grumpy master blacksmith who smokes a pipe, low-pitched, natural film acting.", "moods": {
        "calm": ("He grumbles low and gruffly into his beard, unimpressed, half to himself.", "That is not how you hold a hammer. Give it here. Forty years I have done this, and still nobody brings me coal on time."),
        "shout": ("He barks an order across a noisy workshop, hoarse, rough and low-pitched, not screaming.", "Get your hands off that. Do you know how long it took me to make? Stand back, I'll do it myself!"),
        "hurt": ("He grunts in pain, gruff and annoyed, breathing hard.", "Blast it. That one cracked a rib. Don't fuss, just hand me something to lean on.")}},
    # the two commanders without a squad of their own kind get a shorter set
    "einhyr_champion": {"f0": 110, "voice": "A man of about forty-five with a hard, powerful, metallic low baritone voice and an Icelandic-tinged accent in English. A proud undefeated champion, blunt and sure of himself, cinematic film acting.", "moods": {
        "calm": ("He speaks with cold pride, short and hard sentences.", "They sent twelve against me at the gate. I asked them to fetch more. Nobody has beaten me yet."),
        "shout": ("He shouts a challenge, hard, loud and fearless.", "Send me your strongest! Send them all at once! I will still be standing here when they are gone!"),
        "hurt": ("He speaks through pain, defiant, breath short.", "You hit hard. I will grant you that. But I have not fallen, and I will not fall yet.")}},
    "trailmaster": {"f0": 140, "voice": "A lean man of about fifty-five with a weathered, husky, easy-going voice and a Cumbrian Northern English accent. An old trail guide who has seen everything, relaxed, half smiling, natural film acting.", "moods": {
        "calm": ("He speaks in an easy, relaxed drawl, like at a camp fire.", "I came this way when the bridge was still up. Bad weather, worse company. We'll be across by nightfall, no bother."),
        "shout": ("He calls out to his riders across the wind, loud and sure.", "Ride on, ride on! Don't look back at them! Stay close to me and keep your heads low!"),
        "hurt": ("He grunts in pain, weary, voice fading a little.", "Ah, that's done it. That's gone in deep. You ride on ahead, I'll catch you up.")}},
}

# the buildings: the Ironkin steward of the hall answers for all of them
CAST["buildings"] = dict(CAST["ironkin"], **{"as": "ironkin"})


def mood(who, event):
    return CAST[who].get("events", {}).get(event, MOOD[event])
