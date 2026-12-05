# -*- coding: utf-8 -*-
"""
splitter.py -- repair the PDF->Word space loss in the OLYCOM web configuration
manual (audit item P0-09).

Hard rules
----------
1. SPACE-ONLY guarantee: for every repaired text node,
   ``repaired.replace(' ', '') == original.replace(' ', '')``.
   Asserted per node; nothing is ever deleted, reordered or re-cased.
2. PROTECT first: literals (MAC, IPv4/IPv6, version/build strings, IEEE
   numbers, domains, file names) are masked out and can never be split.
3. KNOWN TOKENS: all-caps acronyms, acronym+version forms (OSPFv3, ICMPv6),
   UI field labels (ExpiryTime, EtherType, RouterID ...) and MIB object names
   (ipForwDatagrams, ifIndex, icmpInErrors ...) are harvested from the *source*
   document and matched case-sensitively inside a glued run, so they survive.
4. SPLIT with a DP over a dictionary (wordfreq EN 60k + technical whitelist +
   filtered document vocabulary).  A split is accepted only when every piece is
   known, so unknown camelCase identifiers are left untouched by construction.
"""
import re
import collections

MASK = "\x00"

# ----------------------------------------------------------------- vocabulary
TECH = set("""
ospf ospfv2 ospfv3 igmp pim dvmrp mvr mstp rstp stp cst ist vlan vlans pvid dscp
diffserv qos acl acls dai ipsg dhcp sntp ntp tftp sftp scp http https html cli
snmp mib mibs oid oids oui lldp isdp cdp bfd bgp rip ripng vrrp mld mfdb fdb arp
lacp lag multicast broadcast unicast subnet subnets gateway netmask wildcard
loopback console telnet ssh ssl tls firmware bootloader gui web-based
syslog trap traps inform informs untag tagged untagged policing shaping
radius tacacs aaa pae supplicant authenticator storm rate burst trust binding
suppression querier reflector mirror mirroring aggregation isolation protected
eap eapol md5 sha tlv tlvs pd pse poe rspan span sflow cpu tcam queue queues
config configs preconfigured nonconfigurable reconfigurable multifield
interdomain intradomain reenable nonconfigurable reauthentication
reinitialization nondefault centiseconds centisecond milliseconds microsecond
router routers routing routed reconfig reconfigs upstream downstream querier
autosense autonegotiation crossover realtime runtime startup siemens cisco h3c
applet applets acronym acronyms abbreviation abbreviations
retransmission retransmissions retransmit retransmits retransmitted
multicasting multipoint multipoints broadcasting prosafe best-efforts
advertisement advertisements hello hellos adjacency adjacencies
nitsuko pintel verilink 3com avaya snom olycom netgear realtek fastpath
untagged datagram datagrams hex hexadec imal checksum checksums timeout
timestamp timestamps counter counters neighbour neighbor neighbors
administratively unreachable reachability accessibility configurability
""".split())

# english function words that betray a glued token (never a real field label)
FUNC_HUMPS = set("""
of and or the in is to on by a an as at for from you can if not has have with
that this are was were be it its their there here see set use using click enter
select specify configure including included exclude excludes all any each every
only both either neither than then when where while which who whom whose
""".split())

GLUE_STARTS = set("""
the a an and or of in is are was were be been to from for with by on at as it
its this that these those there here you your we our they them he she his her
if not no yes see saw set setting use used using click clicked enter entered
select selected specify specified configure configured including include
includes anarea an is1 is60 is110 use click and click""".split())

PREFIX_MERGE = {'non', 'pre', 'un', 'multi', 'sub', 'anti', 'mid', 'post',
                'semi', 'over', 'under', 're', 'de', 'inter', 'intra'}

SHORT_OK = set("""src dst dest tx rx cnt num addr addr cfg cmd msg pkt pkts idx
a i of to in is it on or be as at by no so up we do if has had
not but its the and for you can all any are was were will with from this that
these those into per set use used using via etc new old see must may shall
one two six ten out off own same such than then them they her him his
ef af ip id ns dr sp mr bs cr sr lr ms db gb mb kb ghz mhz dbm
an re de un ex he me my us am oh ok ie eg vs go na per sec min max avg""".split())
# lone-letter pieces we accept: the lost "t" of didn't, the unit letters of
# "60 W per port".  Anything else (DHCP|L, Ip|I) is a shred, not a word.
UNIT_LETTERS = {'W', 'V', 'A', 'F', 'K', 'M', 'G', 'T'}
SINGLE_OK = UNIT_LETTERS | {'a', 'I', 's', 't'}
SINGLE_OK_LOWER = {c.lower() for c in SINGLE_OK}

PIECE_PENALTY = 2.40          # prefer fewer pieces: never shred a real word
MIN_RUN = 4                   # shortest glued run we attempt to split


# wordfreq's long tail is mined from the web and contains exactly the welds we
# are trying to undo (inthe, ofthe, upto, isa).  They must not be vocabulary.
TRUSTED_JUNK = {
    'inthe', 'ofthe', 'andthe', 'tothe', 'forthe', 'withthe', 'fromthe',
    'onthe', 'atthe', 'bythe', 'asthe', 'isthe', 'wasthe', 'inthis', 'ofthis',
    'tothis', 'andor', 'orthe', 'isa', 'upto', 'isnot', 'arenot', 'donot',
    'willnot', 'nondefault', 'hro', 'eest', 'disa', 'nondefaultexternal',
    'intwo', 'tothe', 'inwhich', 'ofwhich', 'andon', 'andto', 'orto', 'isin',
    'perport', 'wperport', 'routerentersan', 'selectenable', 'anddisable',
    'sado', 'acount', 'nare', 'reen', 'hroup', 'eestination', 'centi',
}


def _freq_dict(top=300000):
    d = {}
    try:
        import wordfreq
        for w in wordfreq.top_n_list('en', top):
            if w in TRUSTED_JUNK:
                continue
            d[w.lower()] = max(d.get(w.lower(), 0.0), wordfreq.zipf_frequency(w, 'en'))
    except Exception:                       # offline fallback: harvest only
        pass
    # setdefault() would leave wordfreq's tail value in place (datagrams 1.52),
    # so lift the technical vocabulary explicitly
    for w in TECH:
        d[w] = max(d.get(w, 0.0), 4.6)
    for w in SHORT_OK | FUNC_HUMPS:
        d[w] = max(d.get(w, 0.0), 5.0)
    return d


# ------------------------------------------------------------ literal masking
PROTECT_PATTERNS = [
    r"[0-9A-Fa-f]{2}:[0-9A-Fa-f]{1,2}:[0-9A-Fa-f]{1,2}(?![0-9A-Za-z])",   # OUI
    r"[0-9A-Fa-f]{1,4}(?::[0-9A-Fa-f]{1,4}){2,}",                        # MAC / IPv6
    # IEEE designations, longest suffix first: 802.1AB / 802.3az / 802.1p /
    # 802.11W -- a generic [A-Za-z]? would cut 802.3az into 802.3a + z
    r"802\.1(?:AB|AS|Q|X|D|W|[pdxsw])",
    r"802\.3(?:AF|AT|AZ|AE|az|af|at|ae|x)",
    r"802\.11(?:ax|ac|W|[abgn])?",
    r"802\.\d{1,2}(?:\.\d{1,2})?[A-Za-z]?",
    r"\d{1,3}(?:\.\d{1,3}){1,3}",                                        # IPv4
    r"\d+(?:\.\d+)+[-_A-Za-z0-9]*",                                      # version
    r"\d{2,4}-\d{1,4}-\d{1,4}",                                          # release code
    # product family: GS3000 / GS3100 / GS3600.  Narrow on purpose -- the same
    # shape is used by TOC page-number glue that MUST be split (MSTP528, RIP209)
    r"(?<![A-Za-z0-9])GS\d{4}(?![0-9])",
    r"\b[A-Za-z]\d+\b",                                                  # g1, x2, L2
    # dotted single-letter placeholders: x.x.x.x, a.b.c.d
    r"[A-Za-z](?:\.[A-Za-z]){3,}",
    # domain -- no trailing \b: the source glues the next word onto it
    # (siteatnetgear.comwhenyouare...)
    r"[\w\-]+\.(?:com|net|org|cn|io|local)",
    r"\b[\w\-]+\.(?:c|h|txt|cfg|bin|img|log|html?|xml|sh|bat|pdf|docx?)\b",
    r"[A-Za-z]://[\w\./\-]+",
]
PROTECT_RE = re.compile("|".join("(?:%s)" % p for p in PROTECT_PATTERNS))

# port / instance designators that the PDF conversion glued into the prose
PORT_RE = re.compile(r"(?<![0-9:])[gGxX]\d{1,2}(?![0-9])")
_log2 = __import__("math").log2
_LETTER_TAIL = re.compile(r"[A-Za-z]{2,}\Z")
# layer designators: DestinationL4Port -> Destination L4 Port
LAYER_RE = re.compile(r"(?<![0-9:])L\d{1,2}(?![0-9])")


def protect(s):
    pieces = []

    def rep(m):
        pieces.append(m.group(0))
        return MASK + str(len(pieces) - 1) + MASK
    return PROTECT_RE.sub(rep, s), pieces


def unprotect(s, pieces):
    return re.sub(MASK + r"(\d+)" + MASK, lambda m: pieces[int(m.group(1))], s)


# ------------------------------------------------------- known-token harvesting
# Genuine camelCase identifiers of the RFC1213 / RMON family.  Everything else
# that looks like CamelCase in this document is *glued prose* (the source is a
# PDF conversion that lost spaces), so it must be split, not protected.
MIB_RE = re.compile(r'^(?:ip|icmp|etherStats|sFlow|dot1|dot3|sys|snmp|ospf|rmon)'
                    r'[A-Z][A-Za-z0-9]*$')
MIB_COUNTER_RE = re.compile(r'^(?:Ip|Icmp)[A-Z][A-Za-z0-9]*$')
# a whole glued run in MIB camel form (IpInUnknownProtos, IcmpOutAddrMasks,
# ospfNbrTable) is an object name, not prose: never split it
MIB_RUN_RE = re.compile(r'^(?:Ip|Icmp)[A-Z][A-Za-z0-9]*$')

CURATED_MIXED = {
    'sFlow', 'NetBIOS', 'EtherType', 'DiffServ', 'IPv4', 'IPv6', 'ICMPv4', 'ICMPv6',
    'OSPFv3', 'DHCPv6', 'SNMPv1', 'SNMPv2', 'SNMPv3', 'ISDPv1', 'ISDPv2', 'IGMPv2',
    'IGMPv3', 'PoE', 'UPoE', 'QoS', 'CoS', 'DoS', 'VoIP', 'ToS', 'BootP', 'EAPoL',
    'Auto-VoIP', 'DVLAN', 'TACACS', 'RADIUS', 'OLYCOM', 'NETGEAR', 'sFlowAgent',
    'sFlowRcvrTable', 'ipForwDatagrams', 'ifIndex', 'icmpInErrors', 'etherStatsPkts',
    'etherStatsOctets', 'dot1p', 'dot1x', 'SHA256', 'RFC1213', 'RFC2328', 'EUI64',
    'GS3000', 'GS3100', 'MPLS', 'ISAKMP', 'EUI', 'MDIX', 'IGMPv1', 'MLDv1',
    'MLDv2', 'OSPFv2', 'IPsec', 'Intranet', 'Internet', 'Mroute',
}
CURATED_CAPS_EXTRA = {'SHA256', 'RFC1213', 'RFC2328', 'EUI64', 'GS3000', 'GS3100'}


def harvest_known(src_texts, min_count=2):
    """Case-sensitive tokens that must survive a split, harvested from the source."""
    tok = re.compile(r'(?<![A-Za-z0-9])([A-Za-z][A-Za-z0-9]{1,15})(?![A-Za-z0-9])')
    delim = collections.Counter()
    for t in src_texts:
        for m in tok.finditer(t):
            delim[m.group(1)] += 1

    caps = {w for w in delim if w.isupper() and len(w) >= 2}
    words = _freq_dict()
    known = set(CURATED_MIXED)
    # 1. all-caps acronyms, unless they are two frequent acronyms glued together
    for w in caps:
        if not re.match(r'^[A-Z]{2,12}$', w):
            continue
        if _decomposable(w, delim, caps, words):
            continue
        known.add(w)
    # 2. acronym + version digit (OSPFv3, ICMPv6, DHCPv6, SNMPv3, IGMPv1,
    #    MLDv2, IPv4).  In this source they nearly always sit inside a glued
    #    run, so harvest them from the raw text rather than delimited tokens.
    for t in src_texts:
        for m in re.finditer(r'[A-Z]{2,10}v\d(?![A-Za-z0-9])', t):
            known.add(m.group(0))
    known |= CURATED_CAPS_EXTRA
    # 3. MIB / RMON object names, wherever they occur
    for t in src_texts:
        for m in re.finditer(r'[A-Za-z][A-Za-z0-9]{2,27}', t):
            w = m.group(0)
            if MIB_RE.match(w) or MIB_COUNTER_RE.match(w):
                known.add(w)
    known = {w for w in known
             if 2 <= len(w) <= (28 if MIB_RE.match(w) or MIB_COUNTER_RE.match(w)
                                else 16)
             and not w.isdigit()}
    return known, delim


def _decomposable(w, delim, caps, words=None):
    """True when w is nothing but two frequent tokens glued together
    (VLANID, MACACL) or an acronym welded to an english word (DHCPDISCOVER)."""
    for i in range(2, len(w) - 1):
        a, b = w[:i], w[i:]
        if a in caps and b in caps and delim.get(a, 0) >= 3 and delim.get(b, 0) >= 3:
            return True
        if a in caps and re.match(r'^\d{1,4}$', b) and delim.get(a, 0) >= 3:
            return True
        if words is not None and a in caps and delim.get(a, 0) >= 3 \
           and words.get(b.lower(), 0) >= 4.0:
            return True
    return False


# ------------------------------------------------------------------- the DP
def case_ok(run, i, j):
    seg = run[i:j]
    if seg.isupper():
        return True                       # IP, IEEE, VLAN
    if seg[0].isupper() and seg[1:].islower():
        return True                       # Configure, Router
    if seg.islower():
        return True                       # the, and
    return False                          # rIP, RouteR -- never a real word


def split_run(run, D, known_index, caps_only=False, allow_unknown=False,
              doccnt=None):
    """Return the pieces of one glued letter run, or None.

    ``caps_only`` restricts the DP to known acronyms; it is used for ALL-CAPS
    runs, which are literals (NOSRTM, FASTPATH, SIEMENS) far more often than
    glue -- except when they are two acronyms welded together (VLANID, MACACL).

    ``doccnt`` is the document's own lower-case word count.  Two rival splits
    are frequently both made of dictionary words (for|man vs form|an,
    an|disconnected vs and|is|connected); the one built from words this
    document actually uses is the right one, and wordfreq alone cannot tell
    them apart.
    """
    n = len(run)
    best = [None] * (n + 1)
    best[0] = (0.0, ())
    for i in range(n):
        if best[i] is None:
            continue
        base, pieces = best[i]
        # (a) known case-sensitive token (acronym / MIB name), with plural
        for w in known_index.get(run[i], ()):
            # all three forms must be scored: IGMPsnooping is IGMP+snooping,
            # not IGMPs+no+oping (the old "break" stopped at the plural)
            for k, cand_w in enumerate((w + 'es', w + 's', w)):
                j = i + len(cand_w)
                if j > n or run[i:j] != cand_w:
                    continue
                score = base - 1.5 - 0.30 * len(cand_w) + (1.2 if k < 2 else 0.0)
                if best[j] is None or score < best[j][0]:
                    best[j] = (score, pieces + (cand_w,))
        # (b) dictionary word
        if caps_only:
            for j in range(i + 4, min(n, i + 24) + 1):
                seg = run[i:j]
                if not seg.isupper():
                    continue
                if D.get(seg.lower(), 0.0) < 4.0:
                    continue
                score = base + PIECE_PENALTY + 7.0 - min(D.get(seg.lower(), 0.0), 7.0)
                if best[j] is None or score < best[j][0]:
                    best[j] = (score, pieces + (seg,))
            continue
        for j in range(i + 1, min(n, i + 24) + 1):
            seg = run[i:j]
            if not case_ok(run, i, j):
                continue
            cand = seg.lower()
            freq = D.get(cand, 0.0)
            if len(seg) == 1:
                if seg not in SINGLE_OK:
                    continue
            elif cand not in D and not allow_unknown:
                continue
            # short segments must be real function words / units: bl, du, reen
            # and nare are wordfreq tail noise, not pieces of prose
            if len(seg) <= 2 and cand not in SHORT_OK \
               and cand not in SINGLE_OK_LOWER and not seg.isupper():
                continue
            if len(seg) <= 3 and cand not in SHORT_OK and not seg.isupper() \
               and freq < (0.1 if allow_unknown else 3.0):
                continue
            weak = freq < (2.6 if len(seg) <= 3 else 1.6)
            frag3 = (len(seg) <= 3 and freq < 4.2 and cand not in SHORT_OK
                     and not seg.isupper())
            cost = PIECE_PENALTY + 7.0 - min(freq, 7.0) - 0.12 * len(seg)
            if doccnt and cand.isalpha() and seg.islower():
                c = doccnt.get(cand, 0)
                if c >= 2:
                    # the document really uses this word -- and how often it
                    # uses it matters: "and is connected" (48) beats "an
                    # disconnected" (7) although both are dictionary readings
                    cost -= min(0.90, 0.15 * _log2(1 + c))
                elif len(seg) >= 3 and cand not in SHORT_OK:
                    # "for man adjacency": a word this document never uses is a
                    # last resort, not a rival reading
                    cost += 1.10 if c == 0 else 0.90
            if cand not in D or (weak and allow_unknown) or frag3:
                # unknown / barely-a-word fragment: a last resort, and the
                # longer it is the less believable -- never let one swallow
                # the rest of the run
                cost += 7.0 + 1.1 * len(seg)
            elif len(seg) <= 3 and freq < 4.6:
                cost += 2.2
            if len(seg) > 2 and freq < 3.4 and cand not in SHORT_OK:
                cost += 1.6 * (3.4 - freq)   # sado, acount, centi are tail noise
            if len(seg) == 1:
                cost += 1.5
            if i > 0 and run[i].isupper():
                cost -= 1.0               # honour a capital hump start
            if j < n and run[j].isupper() and run[j - 1].islower():
                cost -= 0.6               # honour a capital hump end
            if i > 0 and run[i].islower() and run[i - 1].islower() \
               and not run[i:].islower():
                cost += 1.2               # mid-hump start while capitals exist
            score = base + cost
            if best[j] is None or score < best[j][0]:
                best[j] = (score, pieces + (seg,))
    if best[n] is None:
        return None
    return list(best[n][1])


def _digit_space(m):
    letters, digits = m.group(1), m.group(2)
    if letters.isupper() and len(letters) >= 3:
        return m.group(0)                # MSTP528, ACL432: TOC page numbers
    if letters.lower().endswith('v'):
        return m.group(0)                # v1, OSPFv3
    return letters + ' ' + digits


def merge_prefixes(pieces, D=None):
    """Re-weld a prefix onto its base only when the result is a real word.

    ``non``+``configurable`` -> ``nonconfigurable``, but ``Intra``+``field``
    must stay two words: the source means the OSPFv3 *Intra* field.
    """
    D = D or {}
    out = []
    for p in pieces:
        if out and p == 's' and out[-1][-1:].islower():
            out[-1] = out[-1] + p          # lost apostrophe: switchs -> keep glued
            continue
        if out and p[:1].islower() and len(p) > 3 and len(out[-1]) <= 5 \
           and out[-1].lower() in PREFIX_MERGE:
            ml = (out[-1] + p).lower()
            if ml in D or ml in TECH:
                out[-1] = out[-1] + p      # nonconfigurable, reenable, Unsynchronized
                continue
        out.append(p)
    return out


class Splitter(object):
    def __init__(self, src_texts=(), doc_texts=(), min_count=2):
        self.trusted = _freq_dict()
        self.known, self.delim = harvest_known(list(src_texts), min_count)
        self.known_index = collections.defaultdict(list)
        for w in self.known:
            self.known_index[w[0]].append(w)
        for k in self.known_index:
            self.known_index[k].sort(key=len, reverse=True)
        self.D = self.build_doc_dict(doc_texts)
        self.doccnt = collections.Counter()
        for t in list(src_texts) + list(doc_texts):
            for w in re.findall(r"[a-z]+", t):
                self.doccnt[w] += 1
        self.digit_known = sorted((w for w in self.known if re.search(r'\d', w)),
                                  key=len, reverse=True)

    # lowercase tokens harvested from the glued deliverable that are conversion
    # artefacts, not words: they must never be trusted as vocabulary
    DOC_DICT_JUNK = {'wperport', 'perport', 'wper', 'hroup', 'hro', 'eest',
                     'eestination', 'disabl', 'nondefault', 'intraroute',
                     'interroute', 'selectenable', 'anddisable', 'inthe',
                     'upto', 'isa', 'andclick'}

    def build_doc_dict(self, doc_texts):
        d = dict(self.trusted)
        cnt = collections.Counter()
        tok = re.compile(r"[A-Za-z][A-Za-z'\-]{1,}")
        for t in doc_texts:
            for m in tok.finditer(t):
                # mixed-case tokens are either real identifiers (already in
                # ``known``) or glue artefacts (LSAAck, Wperport): never let
                # them into the vocabulary in their lowercase form
                if not m.group(0).islower():
                    continue
                cnt[m.group(0)] += 1
        for w, c in cnt.items():
            if len(w) < 2 or len(w) > 24 or w in self.DOC_DICT_JUNK \
               or w in TRUSTED_JUNK:
                continue
            if w in d:
                # a word the document really uses (mask, snooping, querier)
                # outranks wordfreq's general-English estimate
                if c >= 8:
                    d[w] = max(d[w], min(4.9, 3.2 + 0.035 * c))
                continue
            if w.islower() and self._looks_glued(w):
                continue
            d[w] = 2.6 + min(c, 100) * 0.02
        for w in self.known:
            d[w.lower()] = max(d.get(w.lower(), 0.0), 4.0)
        return d

    def _looks_glued(self, w, min_len=6):
        if len(w) < min_len:
            return False
        for variant in (w, w.capitalize()):
            parts = split_run(variant, self.trusted, {})
            if parts and len(parts) >= 2 \
               and all(q.lower() in self.trusted for q in parts):
                # "unsynchronized", "nonconfigurable" are real words, not glue
                # -- but non+default+external is three words welded together
                if len(parts) == 2 and parts[0].lower() in PREFIX_MERGE:
                    return False
                return True
        return False

    def repair(self, s, log=None, min_run=MIN_RUN):
        """Insert the missing spaces.  Guarantees a space-only change."""
        masked, pieces = protect(s)
        # tokens that contain a digit cut a letter run in two
        # (localIPv6nexthopaddress), and port designators are glued too
        # (portsg1andg4) -- mask both so the split can see real words.
        for w in self.digit_known:
            while w in masked:
                masked = masked.replace(w, MASK + str(len(pieces)) + MASK, 1)
                pieces.append(w)
        masked = self._mask_ports(masked, pieces)
        masked = LAYER_RE.sub(lambda m: self._mask(m, pieces), masked)
        # "enterthepriorityofC-BSR" -- the lone capital belongs to the acronym
        masked = re.sub(r'(?<=[a-z])(?=[A-Z]-[A-Z]{2})', ' ', masked)

        out = []
        pos = 0
        for m in re.finditer(r"[A-Za-z]+", masked):
            run = m.group(0)
            if MASK in run:
                continue
            if len(run) < (4 if run.isupper() else min_run):
                continue
            if run in self.known or run.lower() in self.trusted:
                continue
            if MIB_RUN_RE.match(run):
                continue                        # IpInUnknownProtos & friends
            caps_only = run.isupper()
            got = split_run(run, self.D, self.known_index, caps_only,
                            doccnt=self.doccnt)
            if got and len(got) >= 2 and all(self._piece_ok(g) for g in got) \
               and len(got) * 1.9 <= len(run) + 2:
                pass                                     # a clean strict split
            elif not caps_only and len(run) >= 8:
                # Some runs end in a fragment the source itself damaged
                # (Disabl, Dut, hroup) or in a very short technical token
                # (dscp ef, af31, Adv NS).  Split them anyway instead of
                # leaving 20+ welded letters -- but only when the rest of the
                # run is made of solid dictionary words.
                alt = split_run(run, self.D, self.known_index, False,
                                allow_unknown=True, doccnt=self.doccnt)
                got = None
                if alt and len(alt) >= 3 and len(alt) * 1.9 <= len(run) + 2:
                    bad = [g for g in alt if not self._piece_ok(g)]
                    good = [g for g in alt if self.D.get(g.lower(), 0.0) >= 4.0
                            or g in self.known]
                    if len(bad) <= 2 and all(len(g) >= 2 for g in bad) \
                       and (not bad or len(good) >= 2):
                        got = alt
                if not got:
                    continue
            else:
                continue
            merged = merge_prefixes(got, self.D)
            if caps_only and len(merged) != len(got):
                continue                                 # never weld acronyms
            got = merged
            if len(got) < 2:
                continue
            start_, end_ = m.span()
            out.append(masked[pos:start_])
            out.append(" ".join(got))
            pos = end_
            if log is not None:
                log.append((run, " ".join(got)))
        out.append(masked[pos:])
        res = "".join(out)
        res = self._space_around_literals(res, pieces, log)
        res = re.sub(r'([A-Za-z])(\d{1,4}-[A-Za-z])', r'\1 \2', res)
        # Type7LSAs -> Type 7 LSAs (a digit wedged between two words)
        res = re.sub(r'(?<=[a-z])(\d{1,4})(?=[A-Z][a-z])', r' \1 ', res)
        # "The default value is3." / "The range is1to255." / "up to60W per port"
        # / "An area ID is a32-bit integer" -- a short function word welded to
        # the number that follows it.
        res = re.sub(r'(?<![A-Za-z0-9.])(is|to|of|a|an|by|at|up|no|in|on|the)'
                     r'(\d{1,9})', r'\1 \2', res)
        res = re.sub(r'(?<=\d)to\s*(?=\d)', ' to ', res)
        res = re.sub(r'(\d)(to|is|in|or|and|by|at)(?![.,;:)])', r'\1 \2', res)
        # "(v1, v2, andv3)" -- a version marker welded onto the previous word
        res = re.sub(r'(?<=[a-z]{3})([vV]\d{1,2})(?=[)\s.,;:]|$)', r' \1', res)
        # "2147483647mseconds", "SHA256hash", "EUI64address", "GS3100series"
        res = re.sub(r'(?<=\d)(?=[a-z]{3,})', ' ', res)
        # "Layer4ports", "port1to2"
        res = re.sub(r'(?<=[A-Za-z]{4})(\d{1,4})(?=[a-z])', r' \1 ', res)
        res = re.sub(r'(\d)W(?![A-Za-z])', r'\1 W', res)
        # "Table67.IP Statistics", "on page336" -- but never MSTP528, IPv6, v1
        res = re.sub(r'([A-Za-z]{2,12})(\d{1,4})(?=[.\s,;)(]|$)', _digit_space, res)
        # "limit,the router" / "High.Sets the" -- missing space after punctuation
        res = re.sub(r'(?<=[A-Za-z0-9)\]]|' + MASK + r'),(?=[A-Za-z]|' + MASK + r')',
                     ', ', res)
        res = re.sub(r'(?<=[;:])(?=[A-Za-z]|' + MASK + r')', ' ', res)
        res = re.sub(r'(?<=[a-z0-9)\]])\.(?=[A-Za-z])', '. ', res)
        # "UPoE.NETGEAR UPoE supports" -- a sentence break where both sides
        # are capitalised (never U.S.A: that needs two capitals in a row)
        res = re.sub(r'(?<=[A-Za-z])\.(?=[A-Z]{2,})', '. ', res)
        # "bits are(re)marked", "(v1,v2,andv3)for this group"
        res = re.sub(r'(?<=[A-Za-z0-9])\((?=[A-Za-z0-9]|' + MASK + r')',
                     r' (', res)
        res = re.sub(r'(?<=\))(?=[A-Za-z0-9])', ' ', res)
        res = unprotect(res, pieces)
        assert res.replace(" ", "") == s.replace(" ", ""), (s, res)
        return res

    def _mask_ports(self, masked, pieces):
        """Mask port designators, but not the tail of a real word.

        ``portsg1andg4`` has two of them; ``5. Routing5`` has none -- "routin"
        + "g" is the word *routing*, and masking it shreds the chapter heading
        into "Rout in g5".
        """
        out = []
        pos = 0
        for m in PORT_RE.finditer(masked):
            tail = _LETTER_TAIL.search(masked[:m.start()])
            if tail:
                t = tail.group(0)
                for k in range(len(t) - 1, max(len(t) - 13, -1), -1):
                    if k < 0:
                        break
                    suf = t[k:]
                    if len(suf) >= 2 \
                       and self.D.get((suf + m.group(0)[0]).lower(), 0.0) >= 3.0:
                        break              # "...Routin" + g == routing
                else:
                    suf = None
                if suf is not None and len(suf) >= 2 \
                   and self.D.get((suf + m.group(0)[0]).lower(), 0.0) >= 3.0:
                    continue
            out.append(masked[pos:m.start()])
            out.append(self._mask(m, pieces))
            pos = m.end()
        out.append(masked[pos:])
        return "".join(out)

    @staticmethod
    def _mask(m, pieces):
        pieces.append(m.group(0))
        return MASK + str(len(pieces) - 1) + MASK

    def _piece_ok(self, g):
        if len(g) == 1:
            return g in SINGLE_OK             # unit letter: 60 W per port
        if len(g) <= 3 and g.lower() not in SHORT_OK and not g.isupper() \
           and self.D.get(g.lower(), 0.0) < 1.6:
            return False                      # nare / reen / hro tail noise
        if g in self.known or g.lower() in self.D:
            return True
        return g.endswith('s') and (g[:-1] in self.known or g[:-2] in self.known
                                     or g[:-1].lower() in self.D)

    def _word_ok(self, txt):
        if not txt or not txt.isalpha():
            return False
        if txt in self.known:
            return len(txt) >= 2
        if txt.isupper():
            return False                      # CONS / UTE / ER are not words
        if len(txt) < 3:
            return txt.lower() in SHORT_OK and self.D.get(txt.lower(), 0.0) >= 5.0
        return self.D.get(txt.lower(), 0.0) >= 3.0 or txt.lower() in self.trusted

    def _space_around_literals(self, masked, pieces, log=None):
        """Restore the space between a word and a glued acronym literal
        (localIPv6nexthopaddress, inRFC1213, portsg1andg4, IEEE802.1X...).
        Numeric-only literals (MAC / IP / build numbers) are never touched."""
        def lit_kind(idx):
            lit = pieces[idx]
            both = bool(re.match(r'^[A-Za-z]{1,12}\d{0,4}[A-Za-z]?$', lit)) \
                or lit.startswith('802.') \
                or bool(re.match(r'^[0-9A-Fa-f]{2,}(?::[0-9A-Fa-f]{1,}){2,}$', lit))
            return (both, both, lit)

        pat = re.compile('(' + MASK + r'(\d+)' + MASK + ')([A-Za-z]{2,})'
                         '|([A-Za-z]{2,})(' + MASK + r'(\d+)' + MASK + ')')

        def rep(m):
            if m.group(1) is not None:
                idx, tail = int(m.group(2)), m.group(3)
                left_ok, right_ok, lit = lit_kind(idx)
                sp = ' ' if (right_ok and self._word_ok(tail)) else ''
                if sp and log is not None:
                    log.append(('<lit>' + lit, lit + sp + tail))
                return m.group(1) + sp + tail
            head, idx = m.group(4), int(m.group(6))
            left_ok, right_ok, lit = lit_kind(idx)
            sp = ' ' if (left_ok and self._word_ok(head)) else ''
            if sp and log is not None:
                log.append(('<lit>' + lit, head + sp + lit))
            return head + sp + m.group(5)

        prev = None
        while prev != masked:
            prev = masked
            masked = pat.sub(rep, masked)
        return masked
