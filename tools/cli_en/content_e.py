# -*- coding: utf-8 -*-
"""Sections 5, 6 and 7 -- source pages 20-23."""
from model import sec, h2, h3, p, bul, note, rows, ex, table

S5 = sec('Section 5', 'VLAN Config and Line Config Commands',
         'VLAN Config and Line Config Commands', [
    h2('VLAN Config Mode'),
    p('Enter this mode with `vlan 1` in Global Config mode. The prompt changes '
      'to `(NoID) (Config)(Vlan 1)#`.'),
    p('The following commands are available in this mode.'),
    rows([('Format', 'private-vlan {primary | isolated | community}', 'mono'),
          ('Format', 'remote-span', 'mono'),
          ('Mode', 'VLAN Config', 'sans')]),

    h2('Line Config Mode'),
    p('Enter this mode with `line console`, `line telnet`, or `line ssh` in '
      'Global Config mode. The prompt changes to `(NoID) (Config-line)#`.'),
    p('The following commands are available in this mode.'),
    rows([('Format', 'password', 'mono'),
          ('Format', 'login', 'mono'),
          ('Format', 'length <n>', 'mono'),
          ('Format', 'serial {baudrate <n> | timeout <n>}', 'mono'),
          ('Format', 'session-limit <n>', 'mono'),
          ('Format', 'session-timeout <n>', 'mono'),
          ('Format', 'transport input {telnet | ssh | none}', 'mono'),
          ('Format', 'accounting <parameters>', 'mono'),
          ('Format', 'authorization <parameters>', 'mono'),
          ('Mode', 'Line Config', 'sans')]),
    ex(['(NoID) (Config-line)# transport input ssh']),
])

# ------------------------------------------------------- router subcommands
# The source prints these three subcommand tables as Markdown cells, which
# swallowed the "|" of every choice list and glued some placeholders together
# ("area <areaid> {default-cost nssa stub ...}", "network <net><mask>").  The
# pipes and the spaces are restored here; each restoration is listed in the
# delivery note.
OSPF = [
    ['1583compatibility', '1583compatibility',
     'Enables RFC 1583 compatibility.'],
    ['area', 'area <areaid> {default-cost | nssa | stub | ...}',
     'Configures an OSPF area.'],
    ['auto-cost', 'auto-cost reference-bandwidth <1-4294967>',
     'Sets the reference bandwidth.'],
    ['bfd', 'bfd', 'Enables BFD globally.'],
    ['capability', 'capability opaque', 'Sets the OSPF capabilities.'],
    ['default-information', 'default-information originate',
     'Advertises a default route.'],
    ['default-metric', 'default-metric <1-16777214>',
     'Sets the default metric for redistribution.'],
    ['distance', 'distance ospf <n>', 'Sets the administrative distance.'],
    ['distribute-list', 'distribute-list <acl> out', 'Filters routes.'],
    ['enable', 'enable', 'OSPF administrative switch.'],
    ['exit-overflow-interval', 'exit-overflow-interval <seconds>',
     'Sets the overflow exit interval.'],
    ['external-lsdb-limit', 'external-lsdb-limit <n>',
     'Sets the external LSDB limit.'],
    ['log-adjacency-changes', 'log-adjacency-changes',
     'Logs adjacency state changes.'],
    ['max-metric', 'max-metric router-lsa', 'Advertises the maximum metric.'],
    ['maximum-paths', 'maximum-paths <n>',
     'Sets the number of equal-cost paths.'],
    ['network', 'network <net> <mask> area <id>', 'Advertises a network.'],
    ['nsf', 'nsf [ietf] [helper]', 'Configures graceful restart.'],
    ['passive-interface', 'passive-interface [default]',
     'Configures a passive interface.'],
    ['prefix-suppression', 'prefix-suppression', 'Suppresses prefixes.'],
    ['redistribute', 'redistribute <protocol>', 'Redistributes routes.'],
    ['router-id', 'router-id <ipaddr>', 'Sets the router ID.'],
    ['timers', 'timers <parameters>', 'Configures the timers.'],
    ['trapflags', 'trapflags', 'OSPF traps.'],
]

RIP = [
    ['auto-summary', 'auto-summary', 'Enables automatic summarization.'],
    ['default-information', 'default-information originate',
     'Advertises a default route.'],
    ['default-metric', 'default-metric <1-15>', 'Sets the default metric.'],
    ['distance', 'distance <n>', 'Sets the administrative distance.'],
    ['distribute-list', 'distribute-list <acl>', 'Filters routes.'],
    ['enable', 'enable', 'RIP administrative switch.'],
    ['hostroutesaccept', 'hostroutesaccept', 'Accepts host routes.'],
    ['redistribute', 'redistribute <protocol>', 'Redistributes routes.'],
    ['split-horizon', 'split-horizon {none | poison | simple}',
     'Sets split horizon.'],
]

BGP = [
    ['address-family', 'address-family {ipv4 | ipv6 | vpnv4} [unicast]',
     'Selects the address family.'],
    ['aggregate-address', 'aggregate-address <net> <mask>',
     'Configures address aggregation.'],
    ['bgp', 'bgp {always-compare-med | bestpath | ...}',
     'Sets the global BGP parameters.'],
    ['default-information', 'default-information originate',
     'Advertises a default route.'],
    ['default-metric', 'default-metric <n>', 'Sets the default metric.'],
    ['distance', 'distance <n>', 'Sets the administrative distance.'],
    ['distribute-list', 'distribute-list prefix <name> in/out',
     'Filters prefixes.'],
    ['enable', 'enable', 'BGP administrative switch.'],
    ['maximum-paths', 'maximum-paths <n>',
     'Sets the number of equal-cost paths.'],
    ['neighbor', 'neighbor <ip> {activate | ...}', 'Configures a BGP neighbor.'],
    ['network', 'network <net> <mask>', 'Advertises a network.'],
    ['redistribute', 'redistribute <protocol>', 'Redistributes routes.'],
    ['template', 'template peer <name>', 'Configures a neighbor template.'],
    ['timers', 'timers <parameters>', 'Configures the timers.'],
]

_HDR = ['Command', 'Format', 'Description']
_W = [0.25, 0.36, 0.39]
_AL = ['sans', 'mono', 'sans']

S6 = sec('Section 6', 'Router Config Commands', 'Router Config Commands', [
    p('Enter this mode with `router ospf`, `router rip`, or `router bgp <asn>` '
      'in Global Config mode. The prompt changes to '
      '`(NoID) (Config-router)#`.'),

    h3('router ospf'),
    p('Use this command to enable OSPF and to enter OSPF Config mode.'),
    rows([('Format', 'router ospf', 'mono'), ('Mode', 'Global Config', 'sans')]),
    p('The following commands are available in OSPF Config mode.'),
    table('OSPF Config Commands', _HDR, OSPF, _W, _AL),

    h3('router rip'),
    p('Use this command to enable RIP and to enter RIP Config mode.'),
    rows([('Format', 'router rip', 'mono'), ('Mode', 'Global Config', 'sans')]),
    p('The following commands are available in RIP Config mode.'),
    table('RIP Config Commands', _HDR, RIP, _W, _AL),

    h3('router bgp'),
    p('Use this command to enter BGP Config mode.'),
    rows([('Format', 'router bgp <asn>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# router bgp 65001']),
    p('The following commands are available in BGP Config mode.'),
    table('BGP Config Commands', _HDR, BGP, _W, _AL),
])

S7 = sec('Section 7', 'ACL and QoS Commands', 'ACL and QoS Commands', [
    h3('access-list (IP ACL, Single-Line Numbered Form)'),
    p('Use this command to configure an IP ACL. The ACL is a single line that '
      'carries its own sequence number.'),
    rows([('Format', 'access-list {<1-99>|<100-199>} <1-2147483647> '
                     '{permit|deny|remark} ...', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# access-list 101 permit ip any any']),
    p('The `access-list 101 permit ?` help lists the protocols that can be '
      'matched: `<0-255>`, `eigrp`, `every`, `gre`, `icmp`, `igmp`, `ip`, '
      '`ipinip`, `ospf`, `pim`, `tcp`, and `udp`.'),

    h3('mac access-list (MAC ACL)'),
    p('Use this command to configure a MAC ACL.'),
    rows([('Format', 'mac access-list extended <name>', 'mono'),
          ('Format', 'mac access-list resequence', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('class-map / policy-map / service-policy'),
    p('Use these commands to configure the DiffServ classes, the policies, and '
      'the attachment of a policy to an interface.'),
    rows([('Format', 'class-map match-all <name>', 'mono'),
          ('Format', 'policy-map <name> {in|out}', 'mono'),
          ('Format', 'service-policy {in|out} <policy>', 'mono'),
          ('Mode', 'Global Config / Interface Config', 'sans')]),

    h3('classofservice / cos-queue / diffserv / random-detect'),
    p('These commands configure the QoS trust mode, the queues, DiffServ, and '
      'WRED. See Section 3 and Section 4.'),
])
