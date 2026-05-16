#!/usr/bin/env python3
"""
BIP-39 Seed Phrase Recovery Tool
=================================
Supports: 12 / 15 / 18 / 21 / 24 word phrases, 1 missing word
Chains   : Terra/LUNC · Ethereum · BSC · Polygon · Arbitrum · Optimism · Base · Avalanche · Cosmos

Requirements:
    pip install bip_utils requests
"""

import hashlib
import sys
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

ALCHEMY_KEY = "9Ok3LgKguhDSviLsWML0a"

# ── BIP-39 English wordlist (2048 words) ─────────────────────────────────────
BIP39_WORDLIST = [
    "abandon","ability","able","about","above","absent","absorb","abstract",
    "absurd","abuse","access","accident","account","accuse","achieve","acid",
    "acoustic","acquire","across","act","action","actor","actress","actual",
    "adapt","add","addict","address","adjust","admit","adult","advance",
    "advice","aerobic","affair","afford","afraid","again","age","agent",
    "agree","ahead","aim","air","airport","aisle","alarm","album",
    "alcohol","alert","alien","all","alley","allow","almost","alone",
    "alpha","already","also","alter","always","amateur","amazing","among",
    "amount","amused","analyst","anchor","ancient","anger","angle","angry",
    "animal","ankle","announce","annual","another","answer","antenna","antique",
    "anxiety","any","apart","apology","appear","apple","approve","april",
    "arch","arctic","area","arena","argue","arm","armed","armor",
    "army","around","arrange","arrest","arrive","arrow","art","artefact",
    "artist","artwork","ask","aspect","assault","asset","assist","assume",
    "asthma","athlete","atom","attack","attend","attitude","attract","auction",
    "audit","august","aunt","author","auto","autumn","average","avocado",
    "avoid","awake","aware","away","awesome","awful","awkward","axis",
    "baby","bachelor","bacon","badge","bag","balance","balcony","ball",
    "bamboo","banana","banner","bar","barely","bargain","barrel","base",
    "basic","basket","battle","beach","bean","beauty","because","become",
    "beef","before","begin","behave","behind","believe","below","belt",
    "bench","benefit","best","betray","better","between","beyond","bicycle",
    "bid","bike","bind","biology","bird","birth","bitter","black",
    "blade","blame","blanket","blast","bleak","bless","blind","blood",
    "blossom","blouse","blue","blur","blush","board","boat","body",
    "boil","bomb","bone","bonus","book","boost","border","boring",
    "borrow","boss","bottom","bounce","box","boy","bracket","brain",
    "brand","brass","brave","bread","breeze","brick","bridge","brief",
    "bright","bring","brisk","broccoli","broken","bronze","broom","brother",
    "brown","brush","bubble","buddy","budget","buffalo","build","bulb",
    "bulk","bullet","bundle","bunker","burden","burger","burst","bus",
    "business","busy","butter","buyer","buzz","cabbage","cabin","cable",
    "cactus","cage","cake","call","calm","camera","camp","can",
    "canal","cancel","candy","cannon","canoe","canvas","canyon","capable",
    "capital","captain","car","carbon","card","cargo","carpet","carry",
    "cart","case","cash","casino","castle","casual","cat","catalog",
    "catch","category","cattle","caught","cause","caution","cave","ceiling",
    "celery","cement","census","century","cereal","certain","chair","chalk",
    "champion","change","chaos","chapter","charge","chase","chat","cheap",
    "check","cheese","chef","cherry","chest","chicken","chief","child",
    "chimney","choice","choose","chronic","chuckle","chunk","churn","cigar",
    "cinnamon","circle","citizen","city","civil","claim","clap","clarify",
    "claw","clay","clean","clerk","clever","click","client","cliff",
    "climb","clinic","clip","clock","clog","close","cloth","cloud",
    "clown","club","clump","cluster","clutch","coach","coast","coconut",
    "code","coffee","coil","coin","collect","color","column","combine",
    "come","comfort","comic","common","company","concert","conduct","confirm",
    "congress","connect","consider","control","convince","cook","cool","copper",
    "copy","coral","core","corn","correct","cost","cotton","couch",
    "country","couple","course","cousin","cover","coyote","crack","cradle",
    "craft","cram","crane","crash","crater","crawl","crazy","cream",
    "credit","creek","crew","cricket","crime","crisp","critic","crop",
    "cross","crouch","crowd","crucial","cruel","cruise","crumble","crunch",
    "crush","cry","crystal","cube","culture","cup","cupboard","curious",
    "current","curtain","curve","cushion","custom","cute","cycle","dad",
    "damage","damp","dance","danger","daring","dash","daughter","dawn",
    "day","deal","debate","debris","decade","december","decide","decline",
    "decorate","decrease","deer","defense","define","defy","degree","delay",
    "deliver","demand","demise","denial","dentist","deny","depart","depend",
    "deposit","depth","deputy","derive","describe","desert","design","desk",
    "despair","destroy","detail","detect","develop","device","devote","diagram",
    "dial","diamond","diary","dice","diesel","diet","differ","digital",
    "dignity","dilemma","dinner","dinosaur","direct","dirt","disagree","discover",
    "disease","dish","dismiss","disorder","display","distance","divert","divide",
    "divorce","dizzy","doctor","document","dog","doll","dolphin","domain",
    "donate","donkey","donor","door","dose","double","dove","draft",
    "dragon","drama","drastic","draw","dream","dress","drift","drill",
    "drink","drip","drive","drop","drum","dry","duck","dumb",
    "dune","during","dust","dutch","duty","dwarf","dynamic","eager",
    "eagle","early","earn","earth","easily","east","easy","echo",
    "ecology","economy","edge","edit","educate","effort","egg","eight",
    "either","elbow","elder","electric","elegant","element","elephant","elevator",
    "elite","else","embark","embody","embrace","emerge","emotion","employ",
    "empower","empty","enable","enact","end","endless","endorse","enemy",
    "energy","enforce","engage","engine","enhance","enjoy","enlist","enough",
    "enrich","enroll","ensure","enter","entire","entry","envelope","episode",
    "equal","equip","era","erase","erode","erosion","error","erupt",
    "escape","essay","essence","estate","eternal","ethics","evidence","evil",
    "evoke","evolve","exact","example","excess","exchange","excite","exclude",
    "excuse","execute","exercise","exhaust","exhibit","exile","exist","exit",
    "exotic","expand","expect","expire","explain","expose","express","extend",
    "extra","eye","eyebrow","fabric","face","faculty","fade","faint",
    "faith","fall","false","fame","family","famous","fan","fancy",
    "fantasy","farm","fashion","fat","fatal","father","fatigue","fault",
    "favorite","feature","february","federal","fee","feed","feel","female",
    "fence","festival","fetch","fever","few","fiber","fiction","field",
    "figure","file","film","filter","final","find","fine","finger",
    "finish","fire","firm","first","fiscal","fish","fit","fitness",
    "fix","flag","flame","flash","flat","flavor","flee","flight",
    "flip","float","flock","floor","flower","fluid","flush","fly",
    "foam","focus","fog","foil","fold","follow","food","foot",
    "force","forest","forget","fork","fortune","forum","forward","fossil",
    "foster","found","fox","fragile","frame","frequent","fresh","friend",
    "fringe","frog","front","frost","frown","frozen","fruit","fuel",
    "fun","funny","furnace","fury","future","gadget","gain","galaxy",
    "gallery","game","gap","garage","garbage","garden","garlic","garment",
    "gas","gasp","gate","gather","gauge","gaze","general","genius",
    "genre","gentle","genuine","gesture","ghost","giant","gift","giggle",
    "ginger","giraffe","girl","give","glad","glance","glare","glass",
    "glide","glimpse","globe","gloom","glory","glove","glow","glue",
    "goat","goddess","gold","good","goose","gorilla","gospel","gossip",
    "govern","gown","grab","grace","grain","grant","grape","grass",
    "gravity","great","green","grid","grief","grit","grocery","group",
    "grow","grunt","guard","guess","guide","guilt","guitar","gun",
    "gym","habit","hair","half","hammer","hamster","hand","happy",
    "harbor","hard","harsh","harvest","hat","have","hawk","hazard",
    "head","health","heart","heavy","hedgehog","height","hello","helmet",
    "help","hen","hero","hidden","high","hill","hint","hip",
    "hire","history","hobby","hockey","hold","hole","holiday","hollow",
    "home","honey","hood","hope","horn","horror","horse","hospital",
    "host","hotel","hour","hover","hub","huge","human","humble",
    "humor","hundred","hungry","hunt","hurdle","hurry","hurt","husband",
    "hybrid","ice","icon","idea","identify","idle","ignore","ill",
    "illegal","illness","image","imitate","immense","immune","impact","impose",
    "improve","impulse","inch","include","income","increase","index","indicate",
    "indoor","industry","infant","inflict","inform","inhale","inherit","initial",
    "inject","injury","inmate","inner","innocent","input","inquiry","insane",
    "insect","inside","inspire","install","intact","interest","into","invest",
    "invite","involve","iron","island","isolate","issue","item","ivory",
    "jacket","jaguar","jar","jazz","jealous","jeans","jelly","jewel",
    "job","join","joke","journey","joy","judge","juice","jump",
    "jungle","junior","junk","just","kangaroo","keen","keep","ketchup",
    "key","kick","kid","kidney","kind","kingdom","kiss","kit",
    "kitchen","kite","kitten","kiwi","knee","knife","knock","know",
    "lab","label","labor","ladder","lady","lake","lamp","language",
    "laptop","large","later","latin","laugh","laundry","lava","law",
    "lawn","lawsuit","layer","lazy","leader","leaf","learn","leave",
    "lecture","left","leg","legal","legend","leisure","lemon","lend",
    "length","lens","leopard","lesson","letter","level","liar","liberty",
    "library","license","life","lift","light","like","limb","limit",
    "link","lion","liquid","list","little","live","lizard","load",
    "loan","lobster","local","lock","logic","lonely","long","loop",
    "lottery","loud","lounge","love","loyal","lucky","luggage","lumber",
    "lunar","lunch","luxury","lyrics","machine","mad","magic","magnet",
    "maid","mail","main","major","make","mammal","man","manage",
    "mandate","mango","mansion","manual","maple","marble","march","margin",
    "marine","market","marriage","mask","mass","master","match","material",
    "math","matrix","matter","maximum","maze","meadow","mean","measure",
    "meat","mechanic","medal","media","melody","melt","member","memory",
    "mention","menu","mercy","merge","merit","merry","mesh","message",
    "metal","method","middle","midnight","milk","million","mimic","mind",
    "minimum","minor","minute","miracle","mirror","misery","miss","mistake",
    "mix","mixed","mixture","mobile","model","modify","mom","moment",
    "monitor","monkey","monster","month","moon","moral","more","morning",
    "mosquito","mother","motion","motor","mountain","mouse","move","movie",
    "much","muffin","mule","multiply","muscle","museum","mushroom","music",
    "must","mutual","myself","mystery","myth","naive","name","napkin",
    "narrow","nasty","nation","nature","near","neck","need","negative",
    "neglect","neither","nephew","nerve","nest","net","network","neutral",
    "never","news","next","nice","night","noble","noise","nominee",
    "noodle","normal","north","nose","notable","note","nothing","notice",
    "novel","now","nuclear","number","nurse","nut","oak","obey",
    "object","oblige","obscure","observe","obtain","obvious","occur","ocean",
    "october","odor","off","offer","office","often","oil","okay",
    "old","olive","olympic","omit","once","one","onion","online",
    "only","open","opera","opinion","oppose","option","orange","orbit",
    "orchard","order","ordinary","organ","orient","original","orphan","ostrich",
    "other","outdoor","outer","output","outside","oval","oven","over",
    "own","owner","oxygen","oyster","ozone","pact","paddle","page",
    "pair","palace","palm","panda","panel","panic","panther","paper",
    "parade","parent","park","parrot","party","pass","patch","path",
    "patient","patrol","pattern","pause","pave","payment","peace","peanut",
    "pear","peasant","pelican","pen","penalty","pencil","people","pepper",
    "perfect","permit","person","pet","phone","photo","phrase","physical",
    "piano","picnic","picture","piece","pig","pigeon","pill","pilot",
    "pink","pioneer","pipe","pistol","pitch","pizza","place","planet",
    "plastic","plate","play","please","pledge","pluck","plug","plunge",
    "poem","poet","point","polar","pole","police","pond","pony",
    "pool","popular","portion","position","possible","post","potato","pottery",
    "poverty","powder","power","practice","praise","predict","prefer","prepare",
    "present","pretty","prevent","price","pride","primary","print","priority",
    "prison","private","prize","problem","process","produce","profit","program",
    "project","promote","proof","property","prosper","protect","proud","provide",
    "public","pudding","pull","pulp","pulse","pumpkin","punch","pupil",
    "puppy","purchase","purity","purpose","purse","push","put","puzzle",
    "pyramid","quality","quantum","quarter","question","quick","quit","quiz",
    "quote","rabbit","raccoon","race","rack","radar","radio","rail",
    "rain","raise","rally","ramp","ranch","random","range","rapid",
    "rare","rate","rather","raven","raw","razor","ready","real",
    "reason","rebel","rebuild","recall","receive","recipe","record","recycle",
    "reduce","reflect","reform","refuse","region","regret","regular","reject",
    "relax","release","relief","rely","remain","remember","remind","remove",
    "render","renew","rent","reopen","repair","repeat","replace","report",
    "require","rescue","resemble","resist","resource","response","result","retire",
    "retreat","return","reunion","reveal","review","reward","rhythm","rib",
    "ribbon","rice","rich","ride","ridge","rifle","right","rigid",
    "ring","riot","ripple","risk","ritual","rival","river","road",
    "roast","robot","robust","rocket","romance","roof","rookie","room",
    "rose","rotate","rough","round","route","royal","rubber","rude",
    "rug","rule","run","runway","rural","sad","saddle","sadness",
    "safe","sail","salad","salmon","salon","salt","salute","same",
    "sample","sand","satisfy","satoshi","sauce","sausage","save","say",
    "scale","scan","scare","scatter","scene","scheme","school","science",
    "scissors","scorpion","scout","scrap","screen","script","scrub","sea",
    "search","season","seat","second","secret","section","security","seed",
    "seek","segment","select","sell","seminar","senior","sense","sentence",
    "series","service","session","settle","setup","seven","shadow","shaft",
    "shallow","share","shed","shell","sheriff","shield","shift","shine",
    "ship","shiver","shock","shoe","shoot","shop","short","shoulder",
    "shove","shrimp","shrug","shuffle","shy","sibling","sick","side",
    "siege","sight","sign","silent","silk","silly","silver","similar",
    "simple","since","sing","siren","sister","situate","six","size",
    "skate","sketch","ski","skill","skin","skirt","skull","slab",
    "slam","sleep","slender","slice","slide","slight","slim","slogan",
    "slot","slow","slush","small","smart","smile","smoke","smooth",
    "snack","snake","snap","sniff","snow","soap","soccer","social",
    "sock","soda","soft","solar","soldier","solid","solution","solve",
    "someone","song","soon","sorry","sort","soul","sound","soup",
    "source","south","space","spare","spatial","spawn","speak","special",
    "speed","spell","spend","sphere","spice","spider","spike","spin",
    "spirit","split","spoil","sponsor","spoon","sport","spot","spray",
    "spread","spring","spy","square","squeeze","squirrel","stable","stadium",
    "staff","stage","stairs","stamp","stand","start","state","stay",
    "steak","steel","stem","step","stereo","stick","still","sting",
    "stock","stomach","stone","stool","story","stove","strategy","street",
    "strike","strong","struggle","student","stuff","stumble","style","subject",
    "submit","subway","success","such","sudden","suffer","sugar","suggest",
    "suit","summer","sun","sunny","sunset","super","supply","supreme",
    "sure","surface","surge","surprise","surround","survey","suspect","sustain",
    "swallow","swamp","swap","swarm","swear","sweet","swift","swim",
    "swing","switch","sword","symbol","symptom","syrup","system","table",
    "tackle","tag","tail","talent","talk","tank","tape","target",
    "task","taste","tattoo","taxi","teach","team","tell","ten",
    "tenant","tennis","tent","term","test","text","thank","that",
    "theme","then","theory","there","they","thing","this","thought",
    "three","thrive","throw","thumb","thunder","ticket","tide","tiger",
    "tilt","timber","time","tiny","tip","tired","tissue","title",
    "toast","tobacco","today","toddler","toe","together","toilet","token",
    "tomato","tomorrow","tone","tongue","tonight","tool","tooth","top",
    "topic","topple","torch","tornado","tortoise","toss","total","tourist",
    "toward","tower","town","toy","track","trade","traffic","tragic",
    "train","transfer","trap","trash","travel","tray","treat","tree",
    "trend","trial","tribe","trick","trigger","trim","trip","trophy",
    "trouble","truck","true","truly","trumpet","trust","truth","try",
    "tube","tuition","tumble","tuna","tunnel","turkey","turn","turtle",
    "twelve","twenty","twice","twin","twist","two","type","typical",
    "ugly","umbrella","unable","unaware","uncle","uncover","under","undo",
    "unfair","unfold","unhappy","uniform","unique","unit","universe","unknown",
    "unlock","until","unusual","unveil","update","upgrade","uphold","upon",
    "upper","upset","urban","urge","usage","use","used","useful",
    "useless","usual","utility","vacant","vacuum","vague","valid","valley",
    "valve","van","vanish","vapor","various","vast","vault","vehicle",
    "velvet","vendor","venture","venue","verb","verify","version","very",
    "vessel","veteran","viable","vibrant","vicious","victory","video","view",
    "village","vintage","violin","virtual","virus","visa","visit","visual",
    "vital","vivid","vocal","voice","void","volcano","volume","vote",
    "voyage","wage","wagon","wait","walk","wall","walnut","want",
    "warfare","warm","warrior","wash","wasp","waste","water","wave",
    "way","wealth","weapon","wear","weasel","weather","web","wedding",
    "weekend","weird","welcome","west","wet","whale","what","wheat",
    "wheel","when","where","whip","whisper","wide","width","wife",
    "wild","will","win","window","wine","wing","wink","winner",
    "winter","wire","wisdom","wise","wish","witness","wolf","woman",
    "wonder","wood","wool","word","work","world","worry","worth",
    "wrap","wreck","wrestle","wrist","write","wrong","yard","year",
    "yellow","you","young","youth","zebra","zero","zone","zoo",
]

assert len(BIP39_WORDLIST) == 2048
WORD_INDEX = {w: i for i, w in enumerate(BIP39_WORDLIST)}
WORD_SET   = set(BIP39_WORDLIST)

# ── Chain definitions ─────────────────────────────────────────────────────────
CHAINS = [
    # ── Cosmos / Bech32 chains ────────────────────────────────────────────────
    {
        "id": "lunc",   "name": "Terra Classic (LUNC)", "type": "cosmos",
        "coin": 330,    "prefix": "terra",
        "lcd": [
            "https://terra-classic-lcd.publicnode.com",
            "https://rest.cosmos.directory/terra",
        ],
        "denom_filter": ["uluna","uusd"],
    },
    {
        "id": "cosmos", "name": "Cosmos Hub (ATOM)",    "type": "cosmos",
        "coin": 118,    "prefix": "cosmos",
        "lcd": ["https://rest.cosmos.directory/cosmoshub"],
        "denom_filter": ["uatom"],
    },
    {
        "id": "osmo",   "name": "Osmosis (OSMO)",       "type": "cosmos",
        "coin": 118,    "prefix": "osmo",
        "lcd": ["https://rest.cosmos.directory/osmosis"],
        "denom_filter": ["uosmo"],
    },
    # ── EVM chains (Alchemy for 5 main, public nodes for BSC/AVAX) ───────────
    {
        "id": "eth",    "name": "Ethereum (ETH)",           "type": "evm",
        "coin": 60,     "symbol": "ETH",   "decimals": 18,
        "rpc": [f"https://eth-mainnet.g.alchemy.com/v2/{ALCHEMY_KEY}"],
    },
    {
        "id": "polygon","name": "Polygon (MATIC)",          "type": "evm",
        "coin": 60,     "symbol": "MATIC", "decimals": 18,
        "rpc": [f"https://polygon-mainnet.g.alchemy.com/v2/{ALCHEMY_KEY}"],
    },
    {
        "id": "arb",    "name": "Arbitrum (ETH)",           "type": "evm",
        "coin": 60,     "symbol": "ETH",   "decimals": 18,
        "rpc": [f"https://arb-mainnet.g.alchemy.com/v2/{ALCHEMY_KEY}"],
    },
    {
        "id": "op",     "name": "Optimism (ETH)",           "type": "evm",
        "coin": 60,     "symbol": "ETH",   "decimals": 18,
        "rpc": [f"https://opt-mainnet.g.alchemy.com/v2/{ALCHEMY_KEY}"],
    },
    {
        "id": "base",   "name": "Base (ETH)",               "type": "evm",
        "coin": 60,     "symbol": "ETH",   "decimals": 18,
        "rpc": [f"https://base-mainnet.g.alchemy.com/v2/{ALCHEMY_KEY}"],
    },
    {
        "id": "bsc",    "name": "BNB Smart Chain (BNB)",    "type": "evm",
        "coin": 60,     "symbol": "BNB",   "decimals": 18,
        "rpc": ["https://bsc-dataseed.binance.org","https://bsc.publicnode.com"],
    },
    {
        "id": "avax",   "name": "Avalanche C-Chain (AVAX)", "type": "evm",
        "coin": 60,     "symbol": "AVAX",  "decimals": 18,
        "rpc": ["https://api.avax.network/ext/bc/C/rpc","https://avalanche.publicnode.com/ext/bc/C/rpc"],
    },
    # ── All EVM at once ───────────────────────────────────────────────────────
    {
        "id": "allevm", "name": "All EVM chains",       "type": "allevm",
    },
    # ── All chains ────────────────────────────────────────────────────────────
    {
        "id": "all",    "name": "Everything (all chains)", "type": "all",
    },
]

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "seed-recovery/1.0", "Content-Type": "application/json"})


# ─────────────────────────────────────────────────────────────────────────────
# BIP-39 checksum validation (pure Python, variable phrase length)
# ─────────────────────────────────────────────────────────────────────────────
def valid_checksum(words: list[str]) -> bool:
    n = len(words)
    try:
        indices = [WORD_INDEX[w] for w in words]
    except KeyError:
        return False

    bits = 0
    for idx in indices:
        bits = (bits << 11) | idx

    cs_bits      = n // 3                          # 4/5/6/7/8 for 12/15/18/21/24
    entropy_bits = n * 11 - cs_bits
    entropy_len  = entropy_bits // 8               # bytes

    checksum     = bits & ((1 << cs_bits) - 1)
    entropy_int  = bits >> cs_bits
    entropy_bytes = entropy_int.to_bytes(entropy_len, "big")

    expected_byte = hashlib.sha256(entropy_bytes).digest()[0]
    expected_cs   = expected_byte >> (8 - cs_bits)

    return checksum == expected_cs


# ─────────────────────────────────────────────────────────────────────────────
# Address derivation (offline)
# ─────────────────────────────────────────────────────────────────────────────
def derive_address(words: list[str], chain: dict) -> str:
    from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes

    COIN_MAP = {
        330: Bip44Coins.TERRA,
        118: Bip44Coins.COSMOS,
        60:  Bip44Coins.ETHEREUM,
    }

    mnemonic   = " ".join(words)
    seed       = Bip39SeedGenerator(mnemonic).Generate()
    coin_type  = chain["coin"]
    bip44_coin = COIN_MAP[coin_type]

    bip44 = (
        Bip44.FromSeed(seed, bip44_coin)
        .Purpose().Coin().Account(0)
        .Change(Bip44Changes.CHAIN_EXT).AddressIndex(0)
    )
    addr = bip44.PublicKey().ToAddress()

    # For Osmosis: bip_utils returns cosmos... prefix — recompute with osmo prefix
    if chain.get("prefix") and chain["type"] == "cosmos" and chain["id"] == "osmo":
        import bech32
        # Use raw public key bytes and re-encode
        pub_bytes = bip44.PublicKey().RawCompressed().ToBytes()
        import hashlib as _h
        sha = _h.new("sha256", pub_bytes).digest()
        import struct
        ripemd = _h.new("ripemd160", sha).digest()
        from bech32 import bech32_encode, convertbits
        converted = convertbits(ripemd, 8, 5)
        addr = bech32_encode(chain["prefix"], converted)

    return addr


# ─────────────────────────────────────────────────────────────────────────────
# Balance checks
# ─────────────────────────────────────────────────────────────────────────────
def check_cosmos_balance(address: str, chain: dict) -> list[dict]:
    """Returns list of {denom, amount} with amount > 0."""
    results = []
    for endpoint in chain["lcd"]:
        url = f"{endpoint}/cosmos/bank/v1beta1/balances/{address}"
        try:
            resp = SESSION.get(url, timeout=10)
            if resp.status_code != 200:
                continue
            balances = resp.json().get("balances", [])
            filter_d = chain.get("denom_filter")
            for b in balances:
                amt = int(b["amount"])
                if amt > 0:
                    if not filter_d or b["denom"] in filter_d:
                        results.append({"denom": b["denom"], "amount": amt})
            return results          # got a response — stop trying endpoints
        except Exception as exc:
            print(f"\n    [warn] {chain['name']} LCD error: {exc}")
    return results


def check_evm_balance(address: str, chain: dict) -> list[dict]:
    """Returns list of {chain, symbol, balance} with balance > 0."""
    payload = {"jsonrpc":"2.0","method":"eth_getBalance","params":[address,"latest"],"id":1}
    for rpc in chain["rpc"]:
        try:
            resp = SESSION.post(rpc, json=payload, timeout=10)
            if resp.status_code != 200:
                continue
            wei = int(resp.json().get("result","0x0"), 16)
            if wei > 0:
                native = wei / 1e18
                return [{"chain": chain["name"], "symbol": chain["symbol"], "balance": native, "wei": wei}]
            return []
        except Exception as exc:
            print(f"\n    [warn] {chain['name']} RPC error: {exc}")
    return []


def check_balance(address: str, chain: dict) -> list:
    t = chain["type"]
    if t == "cosmos":
        return check_cosmos_balance(address, chain)
    elif t == "evm":
        return check_evm_balance(address, chain)
    return []


# ─────────────────────────────────────────────────────────────────────────────
# Interactive prompts
# ─────────────────────────────────────────────────────────────────────────────
def ask_phrase_length() -> int:
    valid = {12, 15, 18, 21, 24}
    while True:
        raw = input("\nHow many words in the full phrase? [12/15/18/21/24]: ").strip()
        try:
            n = int(raw)
            if n in valid:
                return n
        except ValueError:
            pass
        print(f"  Please enter one of: {sorted(valid)}")


def ask_chain() -> list[dict]:
    evm_chains   = [c for c in CHAINS if c["type"] == "evm"]
    cosmos_chains= [c for c in CHAINS if c["type"] == "cosmos"]
    other_chains = [c for c in CHAINS if c["type"] in ("allevm","all")]

    print("\nAvailable chains:")
    display = [c for c in CHAINS if c["type"] not in ("allevm","all")] + other_chains
    for i, c in enumerate(display, 1):
        print(f"  {i:2d}. {c['name']}")

    while True:
        raw = input("\nSelect chain number(s) — separate with commas for multiple [e.g. 1,4,5]: ").strip()
        selections = []
        try:
            for part in raw.split(","):
                idx = int(part.strip()) - 1
                if 0 <= idx < len(display):
                    selections.append(display[idx])
                else:
                    raise ValueError
        except (ValueError, IndexError):
            print("  Invalid selection — try again.")
            continue

        # Expand meta-selections
        expanded = []
        for sel in selections:
            if sel["type"] == "allevm":
                expanded.extend(evm_chains)
            elif sel["type"] == "all":
                expanded.extend(cosmos_chains + evm_chains)
            else:
                expanded.append(sel)

        # Deduplicate preserving order
        seen = set()
        result = []
        for c in expanded:
            if c["id"] not in seen:
                seen.add(c["id"])
                result.append(c)
        return result


def ask_known_words(total: int) -> list[str]:
    known_count = total - 1
    print(f"\nEnter your {known_count} known words in order (space-separated).")
    print("Use a placeholder like '?' for any word you want to skip.\n")
    while True:
        raw = input(f"Words [{known_count} expected]: ").strip().lower().split()
        if len(raw) != known_count:
            print(f"  Got {len(raw)} words, expected {known_count}. Try again.")
            continue
        bad = [w for w in raw if w != "?" and w not in WORD_SET]
        if bad:
            print(f"  Words not in BIP-39 list: {bad}")
            print("  Check spelling and try again.")
            continue
        return raw


# ─────────────────────────────────────────────────────────────────────────────
# Main search
# ─────────────────────────────────────────────────────────────────────────────
def run_search(total_words: int, known_words: list[str], selected_chains: list[dict]):
    combos       = total_words * 2048
    chain_names  = ", ".join(c["name"] for c in selected_chains)

    print("\n" + "=" * 64)
    print(f"Phrase length : {total_words} words  (1 missing)")
    print(f"Search space  : {total_words} × 2048 = {combos:,} combinations")
    print(f"Chains        : {chain_names}")
    print("=" * 64)

    checksum_hits = []   # (pos, word, {chain_id: address}, funded)

    for pos in range(total_words):
        print(f"\nPosition {pos+1:2d}/{total_words}...")

        for wi, candidate in enumerate(BIP39_WORDLIST):
            print(f"  Testing pos {pos+1:2d}... {wi+1:4d}/2048  [{candidate:<12}]", end="\r")

            phrase = known_words[:pos] + [candidate] + known_words[pos:]

            if not valid_checksum(phrase):
                continue

            print(f"\n  ✓ Checksum PASS  pos={pos+1:2d}  word='{candidate}'")

            # Derive address per chain type (EVM all share same address)
            addrs   = {}
            derived = {}   # type → address
            for chain in selected_chains:
                ctype = "evm" if chain["type"] == "evm" else chain["id"]
                if ctype not in derived:
                    try:
                        derived[ctype] = derive_address(phrase, chain)
                    except Exception as exc:
                        derived[ctype] = None
                        print(f"    [error] {chain['name']} derivation: {exc}")
                addrs[chain["id"]] = derived[ctype]

            # Print derived addresses (once per unique address)
            shown = set()
            for chain in selected_chains:
                addr = addrs[chain["id"]]
                if addr and addr not in shown:
                    shown.add(addr)
                    label = "EVM" if chain["type"] == "evm" else chain["name"]
                    print(f"    {label:<20}: {addr}")

            # Check balances — all chains in parallel
            all_funded = []
            def _check(chain):
                addr = addrs.get(chain["id"])
                if not addr:
                    return chain, []
                return chain, check_balance(addr, chain)

            with ThreadPoolExecutor(max_workers=len(selected_chains)) as ex:
                futures = {ex.submit(_check, c): c for c in selected_chains}
                for fut in as_completed(futures):
                    chain, funded = fut.result()
                    if funded:
                        for f in funded:
                            if chain["type"] == "cosmos":
                                print(f"    🎯 {chain['name']}: {f['amount']} {f['denom']}")
                            else:
                                print(f"    🎯 {chain['name']}: {f['balance']:.6f} {f['symbol']}")
                        all_funded.extend(funded)

            if not all_funded:
                print(f"    Balance: empty on all selected chains")

            checksum_hits.append({
                "pos":    pos + 1,
                "word":   candidate,
                "addrs":  addrs,
                "funded": all_funded,
                "phrase": phrase,
            })

        print(" " * 70, end="\r")

    # ── Summary ───────────────────────────────────────────────────────────────
    print("\n" + "=" * 64)
    print("SUMMARY")
    print("=" * 64)
    print(f"Checksum-valid combinations : {len(checksum_hits)}")
    funded_hits = [h for h in checksum_hits if h["funded"]]
    print(f"Combinations with balance   : {len(funded_hits)}")

    if checksum_hits:
        print(f"\n{'Pos':>4}  {'Word':<12}  {'Funded'}")
        print("-" * 40)
        for h in checksum_hits:
            flag = "🎯 YES" if h["funded"] else "no"
            print(f"  {h['pos']:2d}   {h['word']:<12}  {flag}")

    if funded_hits:
        print("\n🎯 WALLETS WITH BALANCE:")
        for h in funded_hits:
            print(f"\n  Missing word : '{h['word']}'  (position {h['pos']})")
            print(f"  Full phrase  : {' '.join(h['phrase'])}")
            for cid, addr in h["addrs"].items():
                print(f"  Address [{cid}] : {addr}")
            print(f"  Balances     : {h['funded']}")
    else:
        print("\nNo funded wallets found.")
        print("Tip: double-check your word order, or try a different chain.")


# ─────────────────────────────────────────────────────────────────────────────
def main():
    print("╔══════════════════════════════════════════════════════════╗")
    print("║         BIP-39 Seed Phrase Recovery Tool                 ║")
    print("║  Checksum validation is local — only addresses hit APIs  ║")
    print("╚══════════════════════════════════════════════════════════╝")

    total_words     = ask_phrase_length()
    selected_chains = ask_chain()
    known_words     = ask_known_words(total_words)

    print(f"\n  Phrase length : {total_words} words")
    print(f"  Known words   : {' '.join(known_words)}")
    print(f"  Chains        : {', '.join(c['name'] for c in selected_chains)}")
    confirm = input("\nLooks good? Start search? [y/n]: ").strip().lower()
    if confirm != "y":
        print("Aborted.")
        sys.exit(0)

    run_search(total_words, known_words, selected_chains)


if __name__ == "__main__":
    main()
