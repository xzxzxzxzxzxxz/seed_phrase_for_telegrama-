
import hashlib
import hmac
import os
import secrets
import sqlite3
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Mapping, Sequence


WORDS = [
     "abandon", "ability", "able", "about", "above", "absent", "absorb", "abstract",
    "absurd", "abuse", "access", "accident", "account", "accuse", "achieve", "acid",
    "acoustic", "acquire", "across", "act", "action", "actor", "actress", "actual",
    "adapt", "add", "addict", "address", "adjust", "admit", "adult", "advance",
    "advice", "aerobic", "affair", "afford", "afraid", "again", "age", "agent",
    "agree", "ahead", "aim", "air", "airport", "aisle", "alarm", "album",
    "alcohol", "alert", "alien", "all", "alley", "allow", "almost", "alone",
    "alpha", "already", "also", "alter", "always", "amateur", "amazing", "among",
    "amount", "amused", "analyst", "anchor", "ancient", "anger", "angle", "angry",
    "animal", "ankle", "announce", "annual", "another", "answer", "antenna", "antique",
    "anxiety", "any", "apart", "apology", "appear", "apple", "approve", "april",
    "arch", "arctic", "area", "arena", "argue", "arm", "armed", "armor",
    "army", "around", "arrange", "arrest", "arrive", "arrow", "art", "artefact",
    "artist", "artwork", "ask", "aspect", "assault", "asset", "assist", "assume",
    "asthma", "athlete", "atom", "attack", "attend", "attitude", "attract", "auction",
    "audit", "august", "aunt", "author", "auto", "autumn", "average", "avocado",
    "avoid", "awake", "aware", "away", "awesome", "awful", "awkward", "axis",
    "baby", "bachelor", "bacon", "badge", "bag", "balance", "balcony", "ball",
    "bamboo", "banana", "banner", "bar", "barely", "bargain", "barrel", "base",
    "basic", "basket", "battle", "beach", "bean", "beauty", "because", "become",
    "beef", "before", "begin", "behave", "behind", "believe", "below", "belt",
    "bench", "benefit", "best", "betray", "better", "between", "beyond", "bicycle",
    "bid", "bike", "bind", "biology", "bird", "birth", "bitter", "black",
    "blade", "blame", "blanket", "blast", "bleak", "bless", "blind", "blood",
    "blossom", "blouse", "blue", "blur", "blush", "board", "boat", "body",
    "boil", "bomb", "bone", "bonus", "book", "boost", "border", "boring",
    "borrow", "boss", "bottom", "bounce", "box", "boy", "bracket", "brain",
    "brand", "brass", "brave", "bread", "breeze", "brick", "bridge", "brief",
    "bright", "bring", "brisk", "broccoli", "broken", "bronze", "broom", "brother",
    "brown", "brush", "bubble", "buddy", "budget", "buffalo", "build", "bulb",
    "bulk", "bullet", "bundle", "bunker", "burden", "burger", "burst", "bus",
    "business", "busy", "butter", "buyer", "buzz", "cabbage", "cabin", "cable",
    "cactus", "cage", "cake", "call", "calm", "camera", "camp", "can",
    "canal", "cancel", "candy", "cannon", "canoe", "canvas", "canyon", "capable",
    "capital", "captain", "car", "carbon", "card", "cargo", "carpet", "carry",
    "cart", "case", "cash", "casino", "castle", "casual", "cat", "catalog",
    "catch", "category", "cattle", "caught", "cause", "caution", "cave", "ceiling",
    "celery", "cement", "census", "century", "cereal", "certain", "chair", "chalk",
    "champion", "change", "chaos", "chapter", "charge", "chase", "chat", "cheap",
    "check", "cheese", "chef", "cherry", "chest", "chicken", "chief", "child",
    "chimney", "choice", "choose", "chronic", "chuckle", "chunk", "churn", "cigar",
    "cinnamon", "circle", "citizen", "city", "civil", "claim", "clap", "clarify",
    "claw", "clay", "clean", "clerk", "clever", "click", "client", "cliff",
    "climb", "clinic", "clip", "clock", "clog", "close", "cloth", "cloud",
    "clown", "club", "clump", "cluster", "clutch", "coach", "coast", "coconut",
    "code", "coffee", "coil", "coin", "collect", "color", "column", "combine",
    "come", "comfort", "comic", "common", "company", "concert", "conduct", "confirm",
    "congress", "connect", "consider", "control", "convince", "cook", "cool", "copper",
    "copy", "coral", "core", "corn", "correct", "cost", "cotton", "couch",
    "country", "couple", "course", "cousin", "cover", "coyote", "crack", "cradle",
    "craft", "cram", "crane", "crash", "crater", "crawl", "crazy", "cream",
    "credit", "creek", "crew", "cricket", "crime", "crisp", "critic", "crop",
    "cross", "crouch", "crowd", "crucial", "cruel", "cruise", "crumble", "crunch",
    "crush", "cry", "crystal", "cube", "culture", "cup", "cupboard", "curious",
    "current", "curtain", "curve", "cushion", "custom", "cute", "cycle", "dad",
    "damage", "damp", "dance", "danger", "daring", "dash", "daughter", "dawn",
    "day", "deal", "debate", "debris", "decade", "december", "decide", "decline",
    "decorate", "decrease", "deer", "defense", "define", "defy", "degree", "delay",
    "deliver", "demand", "demise", "denial", "dentist", "deny", "depart", "depend",
    "deposit", "depth", "deputy", "derive", "describe", "desert", "design", "desk",
    "despair", "destroy", "detail", "detect", "develop", "device", "devote", "diagram",
    "dial", "diamond", "diary", "dice", "diesel", "diet", "differ", "digital",
    "dignity", "dilemma", "dinner", "dinosaur", "direct", "dirt", "disagree", "discover",
    "disease", "dish", "dismiss", "disorder", "display", "distance", "divert", "divide",
    "divorce", "dizzy", "doctor", "document", "dog", "doll", "dolphin", "domain",
    "donate", "donkey", "donor", "door", "dose", "double", "dove", "draft",
    "dragon", "drama", "drastic", "draw", "dream", "dress", "drift", "drill",
    "drink", "drip", "drive", "drop", "drum", "dry", "duck", "dumb",
    "dune", "during", "dust", "dutch", "duty", "dwarf", "dynamic", "eager",
    "eagle", "early", "earn", "earth", "easily", "east", "easy", "echo",
    "ecology", "economy", "edge", "edit", "educate", "effort", "egg", "eight",
    "either", "elbow", "elder", "electric", "elegant", "element", "elephant", "elevator",
    "elite", "else", "embark", "embody", "embrace", "emerge", "emotion", "employ",
    "empower", "empty", "enable", "enact", "end", "endless", "endorse", "enemy",
    "energy", "enforce", "engage", "engine", "enhance", "enjoy", "enlist", "enough",
    "enrich", "enroll", "ensure", "enter", "entire", "entry", "envelope", "episode",
    "equal", "equip", "era", "erase", "erode", "erosion", "error", "erupt",
    "escape", "essay", "essence", "estate", "eternal", "ethics", "evidence", "evil",
    "evoke", "evolve", "exact", "example", "excess", "exchange", "excite", "exclude",
    "excuse", "execute", "exercise", "exhaust", "exhibit", "exile", "exist", "exit",
    "exotic", "expand", "expect", "expire", "explain", "expose", "express", "extend",
    "extra", "eye", "eyebrow", "fabric", "face", "faculty", "fade", "faint",
    "faith", "fall", "false", "fame", "family", "famous", "fan", "fancy",
    "fantasy", "farm", "fashion", "fat", "fatal", "father", "fatigue", "fault",
    "favorite", "feature", "february", "federal", "fee", "feed", "feel", "female",
    "fence", "festival", "fetch", "fever", "few", "fiber", "fiction", "field",
    "figure", "file", "film", "filter", "final", "find", "fine", "finger",
    "finish", "fire", "firm", "first", "fiscal", "fish", "fit", "fitness",
    "fix", "flag", "flame", "flash", "flat", "flavor", "flee", "flight",
    "flip", "float", "flock", "floor", "flower", "fluid", "flush", "fly",
    "foam", "focus", "fog", "foil", "fold", "follow", "food", "foot",
    "force", "forest", "forget", "fork", "fortune", "forum", "forward", "fossil",
    "foster", "found", "fox", "fragile", "frame", "frequent", "fresh", "friend",
    "fringe", "frog", "front", "frost", "frown", "frozen", "fruit", "fuel",
    "fun", "funny", "furnace", "fury", "future", "gadget", "gain", "galaxy",
    "gallery", "game", "gap", "garage", "garbage", "garden", "garlic", "garment",
    "gas", "gasp", "gate", "gather", "gauge", "gaze", "general", "genius",
    "genre", "gentle", "genuine", "gesture", "ghost", "giant", "gift", "giggle",
    "ginger", "giraffe", "girl", "give", "glad", "glance", "glare", "glass",
    "glide", "glimpse", "globe", "gloom", "glory", "glove", "glow", "glue",
    "goat", "goddess", "gold", "good", "goose", "gorilla", "gospel", "gossip",
    "govern", "gown", "grab", "grace", "grain", "grant", "grape", "grass",
    "gravity", "great", "green", "grid", "grief", "grit", "grocery", "group",
    "grow", "grunt", "guard", "guess", "guide", "guilt", "guitar", "gun",
    "gym", "habit", "hair", "half", "hammer", "hamster", "hand", "happy",
    "harbor", "hard", "harsh", "harvest", "hat", "have", "hawk", "hazard",
    "head", "health", "heart", "heavy", "hedgehog", "height", "hello", "helmet",
    "help", "hen", "hero", "hidden", "high", "hill", "hint", "hip",
    "hire", "history", "hobby", "hockey", "hold", "hole", "holiday", "hollow",
    "home", "honey", "hood", "hope", "horn", "horror", "horse", "hospital",
    "host", "hotel", "hour", "hover", "hub", "huge", "human", "humble",
    "humor", "hundred", "hungry", "hunt", "hurdle", "hurry", "hurt", "husband",
    "hybrid", "ice", "icon", "idea", "identify", "idle", "ignore", "ill",
    "illegal", "illness", "image", "imitate", "immense", "immune", "impact", "impose",
    "improve", "impulse", "inch", "include", "income", "increase", "index", "indicate",
    "indoor", "industry", "infant", "inflict", "inform", "inhale", "inherit", "initial",
    "inject", "injury", "inmate", "inner", "innocent", "input", "inquiry", "insane",
    "insect", "inside", "inspire", "install", "intact", "interest", "into", "invest",
    "invite", "involve", "iron", "island", "isolate", "issue", "item", "ivory",
    "jacket", "jaguar", "jar", "jazz", "jealous", "jeans", "jelly", "jewel",
    "job", "join", "joke", "journey", "joy", "judge", "juice", "jump",
    "jungle", "junior", "junk", "just", "kangaroo", "keen", "keep", "ketchup",
    "key", "kick", "kid", "kidney", "kind", "kingdom", "kiss", "kit",
    "kitchen", "kite", "kitten", "kiwi", "knee", "knife", "knock", "know",
    "lab", "label", "labor", "ladder", "lady", "lake", "lamp", "language",
    "laptop", "large", "later", "latin", "laugh", "laundry", "lava", "law",
    "lawn", "lawsuit", "layer", "lazy", "leader", "leaf", "learn", "leave",
    "lecture", "left", "leg", "legal", "legend", "leisure", "lemon", "lend",
    "length", "lens", "leopard", "lesson", "letter", "level", "liar", "liberty",
    "library", "license", "life", "lift", "light", "like", "limb", "limit",
    "link", "lion", "liquid", "list", "little", "live", "lizard", "load",
    "loan", "lobster", "local", "lock", "logic", "lonely", "long", "loop",
    "lottery", "loud", "lounge", "love", "loyal", "lucky", "luggage", "lumber",
    "lunar", "lunch", "luxury", "lyrics", "machine", "mad", "magic", "magnet",
    "maid", "mail", "main", "major", "make", "mammal", "man", "manage",
    "mandate", "mango", "mansion", "manual", "maple", "marble", "march", "margin",
    "marine", "market", "marriage", "mask", "mass", "master", "match", "material",
    "math", "matrix", "matter", "maximum", "maze", "meadow", "mean", "measure",
    "meat", "mechanic", "medal", "media", "melody", "melt", "member", "memory",
    "mention", "menu", "mercy", "merge", "merit", "merry", "mesh", "message",
    "metal", "method", "middle", "midnight", "milk", "million", "mimic", "mind",
    "minimum", "minor", "minute", "miracle", "mirror", "misery", "miss", "mistake",
    "mix", "mixed", "mixture", "mobile", "model", "modify", "mom", "moment",
    "monitor", "monkey", "monster", "month", "moon", "moral", "more", "morning",
    "mosquito", "mother", "motion", "motor", "mountain", "mouse", "move", "movie",
    "much", "muffin", "mule", "multiply", "muscle", "museum", "mushroom", "music",
    "must", "mutual", "myself", "mystery", "myth", "naive", "name", "napkin",
    "narrow", "nasty", "nation", "nature", "near", "neck", "need", "negative",
    "neglect", "neither", "nephew", "nerve", "nest", "net", "network", "neutral",
    "never", "news", "next", "nice", "night", "noble", "noise", "nominee",
    "noodle", "normal", "north", "nose", "notable", "note", "nothing", "notice",
    "novel", "now", "nuclear", "number", "nurse", "nut", "oak", "obey",
    "object", "oblige", "obscure", "observe", "obtain", "obvious", "occur", "ocean",
    "october", "odor", "off", "offer", "office", "often", "oil", "okay",
    "old", "olive", "olympic", "omit", "once", "one", "onion", "online",
    "only", "open", "opera", "opinion", "oppose", "option", "orange", "orbit",
    "orchard", "order", "ordinary", "organ", "orient", "original", "orphan", "ostrich",
    "other", "outdoor", "outer", "output", "outside", "oval", "oven", "over",
    "own", "owner", "oxygen", "oyster", "ozone", "pact", "paddle", "page",
    "pair", "palace", "palm", "panda", "panel", "panic", "panther", "paper",
    "parade", "parent", "park", "parrot", "party", "pass", "patch", "path",
    "patient", "patrol", "pattern", "pause", "pave", "payment", "peace", "peanut",
    "pear", "peasant", "pelican", "pen", "penalty", "pencil", "people", "pepper",
    "perfect", "permit", "person", "pet", "phone", "photo", "phrase", "physical",
    "piano", "picnic", "picture", "piece", "pig", "pigeon", "pill", "pilot",
    "pink", "pioneer", "pipe", "pistol", "pitch", "pizza", "place", "planet",
    "plastic", "plate", "play", "please", "pledge", "pluck", "plug", "plunge",
    "poem", "poet", "point", "polar", "pole", "police", "pond", "pony",
    "pool", "popular", "portion", "position", "possible", "post", "potato", "pottery",
    "poverty", "powder", "power", "practice", "praise", "predict", "prefer", "prepare",
    "present", "pretty", "prevent", "price", "pride", "primary", "print", "priority",
    "prison", "private", "prize", "problem", "process", "produce", "profit", "program",
    "project", "promote", "proof", "property", "prosper", "protect", "proud", "provide",
    "public", "pudding", "pull", "pulp", "pulse", "pumpkin", "punch", "pupil",
    "puppy", "purchase", "purity", "purpose", "purse", "push", "put", "puzzle",
    "pyramid", "quality", "quantum", "quarter", "question", "quick", "quit", "quiz",
    "quote", "rabbit", "raccoon", "race", "rack", "radar", "radio", "rail",
    "rain", "raise", "rally", "ramp", "ranch", "random", "range", "rapid",
    "rare", "rate", "rather", "raven", "raw", "razor", "ready", "real",
    "reason", "rebel", "rebuild", "recall", "receive", "recipe", "record", "recycle",
    "reduce", "reflect", "reform", "refuse", "region", "regret", "regular", "reject",
    "relax", "release", "relief", "rely", "remain", "remember", "remind", "remove",
    "render", "renew", "rent", "reopen", "repair", "repeat", "replace", "report",
    "require", "rescue", "resemble", "resist", "resource", "response", "result", "retire",
    "retreat", "return", "reunion", "reveal", "review", "reward", "rhythm", "rib",
    "ribbon", "rice", "rich", "ride", "ridge", "rifle", "right", "rigid",
    "ring", "riot", "ripple", "risk", "ritual", "rival", "river", "road",
    "roast", "robot", "robust", "rocket", "romance", "roof", "rookie", "room",
    "rose", "rotate", "rough", "round", "route", "royal", "rubber", "rude",
    "rug", "rule", "run", "runway", "rural", "sad", "saddle", "sadness",
    "safe", "sail", "salad", "salmon", "salon", "salt", "salute", "same",
    "sample", "sand", "satisfy", "satoshi", "sauce", "sausage", "save", "say",
    "scale", "scan", "scare", "scatter", "scene", "scheme", "school", "science",
    "scissors", "scorpion", "scout", "scrap", "screen", "script", "scrub", "sea",
    "search", "season", "seat", "second", "secret", "section", "security", "seed",
    "seek", "segment", "select", "sell", "seminar", "senior", "sense", "sentence",
    "series", "service", "session", "settle", "setup", "seven", "shadow", "shaft",
    "shallow", "share", "shed", "shell", "sheriff", "shield", "shift", "shine",
    "ship", "shiver", "shock", "shoe", "shoot", "shop", "short", "shoulder",
    "shove", "shrimp", "shrug", "shuffle", "shy", "sibling", "sick", "side",
    "siege", "sight", "sign", "silent", "silk", "silly", "silver", "similar",
    "simple", "since", "sing", "siren", "sister", "situate", "six", "size",
    "skate", "sketch", "ski", "skill", "skin", "skirt", "skull", "slab",
    "slam", "sleep", "slender", "slice", "slide", "slight", "slim", "slogan",
    "slot", "slow", "slush", "small", "smart", "smile", "smoke", "smooth",
    "snack", "snake", "snap", "sniff", "snow", "soap", "soccer", "social",
    "sock", "soda", "soft", "solar", "soldier", "solid", "solution", "solve",
    "someone", "song", "soon", "sorry", "sort", "soul", "sound", "soup",
    "source", "south", "space", "spare", "spatial", "spawn", "speak", "special",
    "speed", "spell", "spend", "sphere", "spice", "spider", "spike", "spin",
    "spirit", "split", "spoil", "sponsor", "spoon", "sport", "spot", "spray",
    "spread", "spring", "spy", "square", "squeeze", "squirrel", "stable", "stadium",
    "staff", "stage", "stairs", "stamp", "stand", "start", "state", "stay",
    "steak", "steel", "stem", "step", "stereo", "stick", "still", "sting",
    "stock", "stomach", "stone", "stool", "story", "stove", "strategy", "street",
    "strike", "strong", "struggle", "student", "stuff", "stumble", "style", "subject",
    "submit", "subway", "success", "such", "sudden", "suffer", "sugar", "suggest",
    "suit", "summer", "sun", "sunny", "sunset", "super", "supply", "supreme",
    "sure", "surface", "surge", "surprise", "surround", "survey", "suspect", "sustain",
    "swallow", "swamp", "swap", "swarm", "swear", "sweet", "swift", "swim",
    "swing", "switch", "sword", "symbol", "symptom", "syrup", "system", "table",
    "tackle", "tag", "tail", "talent", "talk", "tank", "tape", "target",
    "task", "taste", "tattoo", "taxi", "teach", "team", "tell", "ten",
    "tenant", "tennis", "tent", "term", "test", "text", "thank", "that",
    "theme", "then", "theory", "there", "they", "thing", "this", "thought",
    "three", "thrive", "throw", "thumb", "thunder", "ticket", "tide", "tiger",
    "tilt", "timber", "time", "tiny", "tip", "tired", "tissue", "title",
    "toast", "tobacco", "today", "toddler", "toe", "together", "toilet", "token",
    "tomato", "tomorrow", "tone", "tongue", "tonight", "tool", "tooth", "top",
    "topic", "topple", "torch", "tornado", "tortoise", "toss", "total", "tourist",
    "toward", "tower", "town", "toy", "track", "trade", "traffic", "tragic",
    "train", "transfer", "trap", "trash", "travel", "tray", "treat", "tree",
    "trend", "trial", "tribe", "trick", "trigger", "trim", "trip", "trophy",
    "trouble", "truck", "true", "truly", "trumpet", "trust", "truth", "try",
    "tube", "tuition", "tumble", "tuna", "tunnel", "turkey", "turn", "turtle",
    "twelve", "twenty", "twice", "twin", "twist", "two", "type", "typical",
    "ugly", "umbrella", "unable", "unaware", "uncle", "uncover", "under", "undo",
    "unfair", "unfold", "unhappy", "uniform", "unique", "unit", "universe", "unknown",
    "unlock", "until", "unusual", "unveil", "update", "upgrade", "uphold", "upon",
    "upper", "upset", "urban", "urge", "usage", "use", "used", "useful",
    "useless", "usual", "utility", "vacant", "vacuum", "vague", "valid", "valley",
    "valve", "van", "vanish", "vapor", "various", "vast", "vault", "vehicle",
    "velvet", "vendor", "venture", "venue", "verb", "verify", "version", "very",
    "vessel", "veteran", "viable", "vibrant", "vicious", "victory", "video", "view",
    "village", "vintage", "violin", "virtual", "virus", "visa", "visit", "visual",
    "vital", "vivid", "vocal", "voice", "void", "volcano", "volume", "vote",
    "voyage", "wage", "wagon", "wait", "walk", "wall", "walnut", "want",
    "warfare", "warm", "warrior", "wash", "wasp", "waste", "water", "wave",
    "way", "wealth", "weapon", "wear", "weasel", "weather", "web", "wedding",
    "weekend", "weird", "welcome", "west", "wet", "whale", "what", "wheat",
    "wheel", "when", "where", "whip", "whisper", "wide", "width", "wife",
    "wild", "will", "win", "window", "wine", "wing", "wink", "winner",
    "winter", "wire", "wisdom", "wise", "wish", "witness", "wolf", "woman",
    "wonder", "wood", "wool", "word", "work", "world", "worry", "worth",
    "wrap", "wreck", "wrestle", "wrist", "write", "wrong", "yard", "year",
    "yellow", "you", "young", "youth", "zebra", "zero", "zone", "zoo"
]


PHRASE_LENGTH = 12
DB_PATH = Path(__file__).resolve().with_name("seeds.db")

# scrypt parameters: deliberately expensive for offline guessing.
SCRYPT_N = 2**16
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_DKLEN = 32
SCRYPT_MAXMEM = 128 * 1024 * 1024


# Normalize user-supplied phrase text into individual lowercase words.
def _normalize_input(words: Sequence[str] | str) -> list[str]:
    """Normalize a 12-word English mnemonic without rejecting repeated words."""
    if isinstance(words, str):
        # Bound input before splitting to avoid excessive memory use.
        if len(words) > 1024:
            raise ValueError("The phrase input is too long.")
        items = words.split()
    elif isinstance(words, Sequence):
        if len(words) != PHRASE_LENGTH:
            raise ValueError("The phrase must contain exactly 12 words.")
        items = list(words)
    else:
        raise TypeError("The phrase must be a string or a sequence of words.")

    if len(items) != PHRASE_LENGTH:
        raise ValueError("The phrase must contain exactly 12 words.")
    if any(not isinstance(word, str) for word in items):
        raise TypeError("Every phrase word must be a string.")

    if any(len(word) > 32 for word in items):
        raise ValueError("A phrase word is too long.")

    if any(any(ord(ch) < 32 or ord(ch) == 127 for ch in word) for word in items):
        raise ValueError("The phrase contains control characters.")
    if any(any(ch.isspace() for ch in word.strip()) for word in items):
        raise ValueError("Each item must contain exactly one word.")

    normalized = [unicodedata.normalize("NFKD", word).strip().lower() for word in items]
    if any(not word for word in normalized):
        raise ValueError("The phrase contains an empty word.")
    unknown = [word for word in normalized if word not in WORDS]
    if unknown:
        raise ValueError("The phrase contains words outside the BIP-39 English list.")
    return normalized


# Validate and normalize a complete BIP-39 recovery phrase.
def normalize_words(words: Sequence[str] | str) -> list[str]:
    """Normalize and validate a 12-word BIP-39 mnemonic, including checksum."""
    normalized = _normalize_input(words)
    indexes = [WORD_INDEX[word] for word in normalized]
    bits = "".join(f"{index:011b}" for index in indexes)
    entropy_bits = bits[:128]
    checksum_bits = bits[128:]
    entropy = int(entropy_bits, 2).to_bytes(16, "big")
    expected_checksum = f"{hashlib.sha256(entropy).digest()[0]:08b}"[:4]
    if not hmac.compare_digest(checksum_bits, expected_checksum):
        raise ValueError("Invalid BIP-39 checksum: the phrase is not a valid mnemonic.")
    return normalized


if len(WORDS) != 2048 or len(set(WORDS)) != 2048:
    raise RuntimeError("The BIP-39 English word list must contain 2048 unique words.")

WORD_INDEX = {word: index for index, word in enumerate(WORDS)}


# Normalize a phrase using the legacy format for backward compatibility.
def _legacy_normalize_words(words: Sequence[str] | str) -> list[str]:
    """Validate phrases made by the previous custom (non-BIP-39) generator."""
    normalized = _normalize_input(words)
    if len(set(normalized)) != PHRASE_LENGTH:
        raise ValueError("Legacy phrases must contain 12 distinct words.")
    return normalized


@contextmanager
# Open a SQLite connection with the configured database settings.
def _db_connection() -> Iterator[sqlite3.Connection]:
    """Open a local SQLite DB with conservative durability/privacy settings."""
    if DB_PATH.exists() and DB_PATH.is_symlink():
        raise RuntimeError("The database path must not be a symbolic link.")
    conn = sqlite3.connect(DB_PATH, timeout=10)
    try:
        conn.execute("PRAGMA busy_timeout = 10000")
        conn.execute("PRAGMA secure_delete = ON")
        conn.execute("PRAGMA journal_mode = DELETE")
        conn.execute("PRAGMA synchronous = FULL")
        conn.execute("PRAGMA temp_store = MEMORY")
        conn.execute("PRAGMA trusted_schema = OFF")
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# Restrict database file permissions where the operating system supports it.
def _restrict_database_file_permissions() -> None:
    """
    Apply owner-only file permissions on POSIX systems.

    On Windows, access control is managed by the folder's NTFS permissions.
    This function deliberately does not run shell commands or claim that
    chmod provides Windows access control.
    """
    if os.name == "posix" and DB_PATH.exists():
        try:
            DB_PATH.chmod(0o600)
        except OSError as exc:
            raise RuntimeError(
                "Could not restrict database file permissions."
            ) from exc


# Create the required database tables and indexes if they do not already exist.
def init_db() -> None:
    """Create the database/table automatically on first use."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _db_connection() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS seed_phrases (
                user_id TEXT PRIMARY KEY,
                seed_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        # Detect damaged database files early instead of silently continuing.
        check = conn.execute("PRAGMA quick_check").fetchone()
        if not check or check[0] != "ok":
            raise RuntimeError("Database integrity check failed.")
        columns = {
            row[1] for row in conn.execute("PRAGMA table_info(seed_phrases)")
        }
        if not {"user_id", "seed_hash", "created_at"}.issubset(columns):
            raise RuntimeError("Database schema is incomplete or incompatible.")
    _restrict_database_file_permissions()


# Run a SQLite integrity check and report whether the database is healthy.
def check_database_integrity() -> bool:
    """Return False if SQLite reports corruption or the expected table is missing."""
    try:
        init_db()
        with _db_connection() as conn:
            result = conn.execute("PRAGMA integrity_check").fetchone()
            return bool(result and result[0] == "ok")
    except (OSError, sqlite3.Error, RuntimeError):
        return False


# Generate a new twelve-word recovery phrase from the BIP-39 word list.
def generate_seed_phrase() -> list[str]:
    """Generate a standards-compliant 12-word BIP-39 English mnemonic."""
    entropy = secrets.token_bytes(16)  # 128 bits
    entropy_bits = f"{int.from_bytes(entropy, 'big'):0128b}"
    checksum_bits = f"{hashlib.sha256(entropy).digest()[0]:08b}"[:4]
    bits = entropy_bits + checksum_bits
    indexes = [int(bits[i:i + 11], 2) for i in range(0, 132, 11)]
    return [WORDS[index] for index in indexes]


# Derive a secure scrypt digest from the phrase bytes and salt.
def _derive_hash(phrase_bytes: bytes, salt: bytes) -> bytes:
    return hashlib.scrypt(
        phrase_bytes,
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_DKLEN,
        maxmem=SCRYPT_MAXMEM,
    )


# Create a salted scrypt verifier for a recovery phrase without storing the phrase itself.
def hash_seed_phrase(words: Sequence[str] | str) -> str:
    """Hash a valid BIP-39 phrase; never store the phrase itself."""
    normalized = normalize_words(words)
    salt = secrets.token_bytes(16)
    digest = _derive_hash(" ".join(normalized).encode("utf-8"), salt)
    return f"scrypt-bip39-v2${salt.hex()}${digest.hex()}"


# Compare a supplied recovery phrase with its stored verifier.
def verify_seed_phrase(words: Sequence[str] | str, stored_hash: str) -> bool:
    """Verify new BIP-39 hashes and legacy hashes from the previous version."""
    try:
        if not isinstance(stored_hash, str):
            return False
        parts = stored_hash.split("$")
        if len(parts) != 3:
            return False
        algorithm, salt_hex, expected_hex = parts
        if len(salt_hex) != 32 or len(expected_hex) != SCRYPT_DKLEN * 2:
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(expected_hex)
        if len(salt) != 16 or len(expected) != SCRYPT_DKLEN:
            return False

        if algorithm == "scrypt-bip39-v2":
            normalized = normalize_words(words)
        elif algorithm == "scrypt-v1":
            normalized = _legacy_normalize_words(words)
        else:
            return False

        actual = _derive_hash(" ".join(normalized).encode("utf-8"), salt)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError, MemoryError, OverflowError):
        return False


# Validate and normalize the account identifier used by the database.
def _normalize_user_id(user_id: str) -> str:
    if not isinstance(user_id, str):
        raise TypeError("user_id must be a string.")
    normalized = user_id.strip()
    if not normalized or len(normalized) > 256:
        raise ValueError("user_id must contain between 1 and 256 characters.")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in normalized):
        raise ValueError("user_id must not contain control characters.")
    return normalized


# Store the salted recovery-phrase verifier for a user account.
def save_user_seed(user_id: str, words: Sequence[str] | str) -> str:
    """
    Store only a salted scrypt hash; never store the recovery phrase.

    Raises sqlite3.IntegrityError if this user_id already exists. This avoids
    silently replacing an existing recovery verifier.
    """
    normalized_user_id = _normalize_user_id(user_id)
    seed_hash = hash_seed_phrase(words)
    init_db()
    with _db_connection() as conn:
        conn.execute(
            "INSERT INTO seed_phrases (user_id, seed_hash) VALUES (?, ?)",
            (normalized_user_id, seed_hash),
        )
    _restrict_database_file_permissions()
    return seed_hash


# Retrieve the stored recovery-phrase verifier for a user account.
def get_user_seed_hash(user_id: str) -> str | None:
    normalized_user_id = _normalize_user_id(user_id)
    init_db()
    with _db_connection() as conn:
        row = conn.execute(
            "SELECT seed_hash FROM seed_phrases WHERE user_id = ?",
            (normalized_user_id,),
        ).fetchone()
    return row[0] if row else None


# Check whether a supplied recovery phrase can restore the specified account.
def restore_by_seed(user_id: str, words: Sequence[str] | str) -> bool:
    """Verify a recovery phrase against the stored hash."""
    try:
        stored_hash = get_user_seed_hash(user_id)
    except (TypeError, ValueError, RuntimeError):
        return False
    if stored_hash is None:
        return False
    return verify_seed_phrase(words, stored_hash)


if __name__ == "__main__":
    init_db()
    print("Database is ready.")
    print("Database integrity:", "OK" if check_database_integrity() else "FAILED")
    print("Only salted verification hashes are stored; phrases are not encrypted or recoverable.")
    print("Do not enter real wallet recovery phrases into a demo application.")


# --- Random three-word confirmation helpers (added without replacing the original code) ---

# Select three distinct random word positions for phrase confirmation.
def get_random_verification_positions() -> tuple[int, int, int]:
    """Return three distinct, randomly selected 1-based positions (1..12)."""
    return tuple(sorted(secrets.SystemRandom().sample(range(1, PHRASE_LENGTH + 1), 3)))


# Validate the three answers entered for the selected phrase positions.
def verify_selected_words(
    original_words: Sequence[str] | str,
    answers: Mapping[int, str],
    positions: Sequence[int],
) -> bool:
    """Check only the three requested positions without returning/displaying the phrase.

    `positions` uses human-friendly 1-based indexes (1..12).
    `answers` maps each requested position to the word entered by the user.
    The GUI should display only the position numbers and provide blank input fields;
    it should not put the original words into labels, clipboard, or input defaults.
    """
    try:
        normalized = normalize_words(original_words)
        requested = tuple(positions)
        if len(requested) != 3 or len(set(requested)) != 3:
            return False
        if any(not isinstance(pos, int) or isinstance(pos, bool) or not 1 <= pos <= PHRASE_LENGTH
               for pos in requested):
            return False
        if not isinstance(answers, Mapping) or set(answers) != set(requested):
            return False
        for position in requested:
            entered = answers[position]
            if not isinstance(entered, str):
                return False
            candidate = unicodedata.normalize("NFKD", entered).strip().lower()
            if not hmac.compare_digest(candidate, normalized[position - 1]):
                return False
        return True
    except (TypeError, ValueError, KeyError):
        return False


# --- Clipboard protection helper for Tkinter verification input widgets ---
# Bind handlers that block common copy commands on a Tkinter input widget.
def disable_copy_from_widget(widget):
    """Block common copy shortcuts/events on a Tkinter Entry or Text widget.

    Call this on each blank input widget used to confirm the three random words,
    for example: disable_copy_from_widget(word_entry).
    This is a UI convenience only; it cannot prevent screenshots, external
    clipboard tools, accessibility software, or copying outside this widget.
    """
    # Stop a copy event from being handled by the Tkinter widget.
    def _block_copy(_event=None):
        return "break"

    for sequence in (
        "<<Copy>>",
        "<Control-c>", "<Control-C>",
        "<Control-Insert>",
        "<Meta-c>", "<Meta-C>",
    ):
        widget.bind(sequence, _block_copy, add="+")

    # Also prevent the widget's standard selection-copy behavior via key bindings.
    # Do not block paste: users may still need to enter a word they copied elsewhere.
    return widget
