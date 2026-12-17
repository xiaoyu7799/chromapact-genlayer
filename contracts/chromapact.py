# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
import json


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pack(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"))


def agreed(pair):
    def observe():
        return source(pair)

    def validator(candidate):
        if not isinstance(candidate, gl.vm.Return):
            return False
        try:
            return candidate.calldata == observe()
        except Exception:
            return False

    return json.loads(gl.vm.run_nondet_unsafe(observe, validator))


def fetch(url):
    response = gl.nondet.web.get(url)
    require(response.status == 200 and len(response.body) < 100000, "SOURCE_UNAVAILABLE")
    return json.loads(response.body, parse_float=str)


def actor():
    return str(gl.message.sender_address).lower()


# sRGB linear components, scaled by 10**9 and rounded to nearest integer.
LINEAR = (
    0, 303527, 607054, 910581, 1214108, 1517635, 1821162, 2124689,
    2428216, 2731743, 3035270, 3346536, 3676507, 4024717, 4391442, 4776953,
    5181517, 5605392, 6048833, 6512091, 6995410, 7499032, 8023193, 8568126,
    9134059, 9721217, 10329823, 10960094, 11612245, 12286488, 12983032, 13702083,
    14443844, 15208514, 15996293, 16807376, 17641954, 18500220, 19382361, 20288563,
    21219010, 22173885, 23153366, 24157632, 25186860, 26241222, 27320892, 28426040,
    29556834, 30713444, 31896033, 33104767, 34339807, 35601315, 36889450, 38204372,
    39546235, 40915197, 42311411, 43735029, 45186204, 46665086, 48171824, 49706566,
    51269458, 52860647, 54480276, 56128490, 57805430, 59511238, 61246054, 63010018,
    64803267, 66625939, 68478170, 70360096, 72271851, 74213568, 76185381, 78187422,
    80219820, 82282707, 84376212, 86500462, 88655586, 90841711, 93058963, 95307467,
    97587347, 99898728, 102241733, 104616484, 107023103, 109461711, 111932428, 114435374,
    116970668, 119538428, 122138772, 124771818, 127437680, 130136477, 132868322, 135633330,
    138431615, 141263291, 144128471, 147027266, 149959790, 152926152, 155926464, 158960835,
    162029376, 165132195, 168269400, 171441101, 174647404, 177888416, 181164244, 184474995,
    187820772, 191201683, 194617830, 198069320, 201556254, 205078736, 208636870, 212230757,
    215860500, 219526200, 223227957, 226965874, 230740049, 234550582, 238397574, 242281122,
    246201327, 250158285, 254152094, 258182853, 262250658, 266355605, 270497791, 274677312,
    278894263, 283148740, 287440838, 291770650, 296138271, 300543794, 304987314, 309468923,
    313988713, 318546778, 323143209, 327778098, 332451536, 337163615, 341914425, 346704056,
    351532600, 356400144, 361306780, 366252596, 371237680, 376262123, 381326011, 386429434,
    391572478, 396755231, 401977780, 407240212, 412542613, 417885071, 423267670, 428690497,
    434153636, 439657174, 445201195, 450785783, 456411023, 462077000, 467783796, 473531496,
    479320183, 485149940, 491020850, 496932995, 502886458, 508881321, 514917665, 520995573,
    527115126, 533276404, 539479489, 545724461, 552011402, 558340390, 564711506, 571124829,
    577580440, 584078418, 590618841, 597201788, 603827339, 610495571, 617206562, 623960392,
    630757136, 637596874, 644479682, 651405637, 658374817, 665387298, 672443157, 679542470,
    686685312, 693871761, 701101892, 708375780, 715693501, 723055129, 730460740, 737910409,
    745404210, 752942217, 760524505, 768151147, 775822218, 783537792, 791297940, 799102738,
    806952258, 814846572, 822785754, 830769877, 838799012, 846873232, 854992608, 863157213,
    871367119, 879622397, 887923118, 896269353, 904661174, 913098652, 921581856, 930110858,
    938685728, 947306537, 955973353, 964686248, 973445290, 982250550, 991102097, 1000000000,
)


def luminance(color):
    require(len(color) == 7 and color[0] == "#" and
            all(c in "0123456789abcdef" for c in color[1:]), "OPAQUE_RGB_REQUIRED")
    r, g, b = [LINEAR[int(color[i:i+2], 16)] for i in (1, 3, 5)]
    return 2126*r + 7152*g + 722*b


def ratio(ink, paper):
    a, b = luminance(ink), luminance(paper)
    offset = 500000000000
    return (max(a, b) + offset) * 10000 // (min(a, b) + offset)


def token(data, name):
    group, key = name.split(".")
    return data[group][key].lower()


def source(pair):
    ink, paper = pair
    samples = []
    for mode in ("light", "dark"):
        data = fetch("https://cdn.jsdelivr.net/npm/@primer/primitives@latest/dist/json/colors/" + mode + ".json")
        fg, bg = token(data, ink), token(data, paper)
        samples.append(dict(mode=mode, ink=fg, paper=bg, ratio=ratio(fg, bg)))
    return pack(samples)


class ChromaPact(gl.Contract):
    records: TreeMap[str, str]
    count: u256

    def __init__(self):
        self.count = u256(0)

    @gl.public.write
    def issue(self, ink: str, paper: str, minimum: int) -> str:
        require(ink in ("fg.default", "fg.muted", "fg.onEmphasis", "accent.fg",
                        "success.fg", "danger.fg", "attention.fg"), "BAD_INK")
        require(paper in ("canvas.default", "canvas.inset", "accent.emphasis",
                          "danger.emphasis", "success.emphasis"), "BAD_PAPER")
        require(minimum in (45000, 70000), "BAD_STANDARD")
        samples = agreed((ink, paper))
        passed = all(s["ratio"] >= minimum for s in samples)
        self.count = u256(int(self.count) + 1)
        key = str(int(self.count))
        self.records[key] = pack(dict(issuer=actor(), ink=ink, paper=paper, minimum=minimum,
                                      samples=samples, status="ISSUED" if passed else "HELD"))
        return key

    @gl.public.write
    def recheck(self, key: str) -> str:
        record = json.loads(self.inspect(key))
        require(record["status"] == "ISSUED", "NOT_ACTIVE")
        current = agreed((record["ink"], record["paper"]))
        if current != record["samples"]:
            record["status"] = "STALE"
            record["replacement"] = current
        record["checks"] = record.get("checks", 0) + 1
        record["checkedBy"] = actor()
        self.records[key] = pack(record)
        return key

    @gl.public.view
    def css(self, key: str) -> str:
        record = json.loads(self.inspect(key))
        require(record["status"] == "ISSUED", "NOT_ACTIVE")
        light, dark = record["samples"]
        return (":root{--ink:" + light["ink"] + ";--paper:" + light["paper"] +
                "}\n@media(prefers-color-scheme:dark){:root{--ink:" + dark["ink"] +
                ";--paper:" + dark["paper"] + "}}")

    @gl.public.view
    def inspect(self, key: str) -> str:
        require(bool(self.records.get(key, "")), "UNKNOWN_RECORD")
        return self.records[key]

    @gl.public.view
    def latest(self) -> str:
        return str(int(self.count))
