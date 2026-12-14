# -*- coding: utf-8 -*-
"""Sections 8, 9 and 10 -- source pages 23-28."""
from model import sec, h2, h3, p, bul, note, rows, ex, table, code

# ------------------------------------------------------------- show keywords
SHOW = [
    ['aaa / users / loginsession / passwords', 'AAA users and sessions'],
    ['access / access-lists', 'Access management / IP ACLs'],
    ['accounting / authentication / authorization',
     'Accounting, authentication, and authorization lists'],
    ['arp / ip arp', 'ARP cache / DAI'],
    ['auto-voip / voice', 'Voice VLAN'],
    ['backup-config / startup-config / running-config',
     'Configurations (backup, startup, running)'],
    ['bfd / udld', 'BFD / UDLD'],
    ['bgp / ip bgp', 'BGP'],
    ['bist', 'System BIST'],
    ['bootpdhcprelay / dhcp', 'DHCP relay'],
    ['bootvar', 'Boot image'],
    ['capture / cpu-traffic / process / mbuf / msg-queue',
     'CPU capture, traffic, processes, and buffers'],
    ['class-map / policy-map / service-policy', 'DiffServ'],
    ['classofservice / cos-queue / diffserv', 'QoS'],
    ['clibanner', 'CLI banner'],
    ['clock / sntp', 'Time / SNTP'],
    ['dampening', 'Link dampening'],
    ['debugging', 'Debugging configuration'],
    ['dos-control', 'DoS protection'],
    ['dot1x', '802.1X'],
    ['dvlan-tunnel', 'QinQ'],
    ['environment / hardware', 'Environment / hardware information'],
    ['erps', 'Ring protection'],
    ['errdisable', 'Error disable'],
    ['ethernet', 'Ethernet parameters'],
    ['eventlog / logging / traplogs', 'Event log / logging'],
    ['fiber-ports', 'Fiber port status'],
    ['flowcontrol', 'Flow control'],
    ['forwardingdb / mac-addr-table / mac-address-table / mac',
     'Forwarding database / MAC address table'],
    ['garp / gmrp / gvrp', 'GARP / GMRP / GVRP'],
    ['hosts / ip', 'Host resolution / IP'],
    ['igmpsnooping / mldsnooping / mvr', 'Multicast snooping'],
    ['interface / interfaces', 'IP interfaces / interface information'],
    ['ipv6', 'IPv6'],
    ['isdp / lldp', 'Neighbor discovery'],
    ['lacp / port-channel', 'Link aggregation'],
    ['link', 'Link dependency groups'],
    ['llpf', 'Link-level protocol filtering'],
    ['loop-protect', 'Loop protection'],
    ['media-redundancy', 'MRP'],
    ['monitor', 'Mirroring'],
    ['network', 'In-band management'],
    ['platform / slot / supported / sdm',
     'Platform, slots, supported models, and SDM templates'],
    ['poe', 'PoE power status and port information'],
    ['port / switchport', 'Ports / Layer 2 mode'],
    ['port-security', 'Port security'],
    ['protocol', 'Protocol VLAN'],
    ['radius / tacacs', 'Authentication servers'],
    ['rmon / sflow / stats', 'Monitoring and sampling statistics'],
    ['route-map / routing', 'Route maps / routing'],
    ['serial / terminal', 'Serial port / terminal'],
    ['snmp / snmp-server / trapflags', 'SNMP'],
    ['spanning-tree', 'Spanning tree'],
    ['storm-control', 'Storm control'],
    ['sysinfo / version', 'System information / version'],
    ['tech-support', 'One-step troubleshooting collection'],
    ['telnet / telnetcon', 'Telnet configuration'],
    ['time-range', 'Time ranges'],
    ['vlan', 'VLAN'],
]

WATCHDOG_EX = [
    '(NoID) # configure',
    '(NoID) (Config)# interface 0/1',
    '(NoID) (Interface 0/1)# poe power limit class-based',
    '(NoID) (Interface 0/1)# poe watchdog enable',
    '(NoID) (Interface 0/1)# poe watchdog detect-mode icmp',
    '(NoID) (Interface 0/1)# poe watchdog ip 192.168.3.50',
    '(NoID) (Interface 0/1)# poe watchdog interval 30',
    '(NoID) (Interface 0/1)# poe watchdog failure-count 3',
    '(NoID) (Interface 0/1)# write memory',
]

S8 = sec('Section 8', 'show Commands', 'show Commands', [
    p('The `show ?` help lists more than 100 subcommands on this device. They '
      'are all listed in Table 7 in alphabetical order. Confirm the output of '
      'a specific query with `show <keyword> ?`.'),
    p('The `show version` command is valid in Privileged EXEC mode and '
      'displays the device model, the firmware version, the bootcode, and '
      'related information. In User EXEC mode `show` provides a read-only '
      'subset only, so use `enable` to enter Privileged EXEC mode before you '
      'run a query.'),
    table('show Keywords', ['Keyword', 'Description'], SHOW,
          [0.46, 0.54], ['mono', 'sans']),

    h3('show poe'),
    p('Use this command to display the global PoE status: the external module, '
      'the total power, the thresholds, and the power supply mode.'),
    rows([('Format', 'show poe', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # show poe']),

    h3('show poe port'),
    p('Use this command to display the port-level PoE configuration, the '
      'real-time PoE information, and the PoE watchdog status. The PoE ports '
      'are 0/1 to 0/24 (24 electrical ports).'),
    rows([('Format', 'show poe port configuration interface '
                     '{<slot/port> | all}', 'mono'),
          ('Format', 'show poe port info interface {<slot/port> | all}',
           'mono'),
          ('Format', 'show poe port watchdog interface {<slot/port> | all}',
           'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # show poe port configuration interface all']),
    p('The following example shows the interface-level PoE watchdog:'),
    code(WATCHDOG_EX),
])

S9 = sec('Section 9', 'Typical Configuration Examples',
         'Typical Configuration Examples', [
    p('All of the following examples use the syntax that was collected from '
      'this device. They can be used as the baseline for production; change '
      'the variables to match the site.'),

    h2('9.1 Device Running Configuration'),
    p('The following configuration was collected with `show running-config`:'),
    code(['network parms 192.168.3.243 255.255.255.0 0.0.0.0',
          'snmp-server enable',
          'vlan database',
          'exit',
          'configure',
          'aaa authentication dot1x default radius',
          'line console',
          'exit',
          'line telnet',
          'exit',
          'line ssh',
          'exit',
          'no access management',
          'no spanning-tree',
          'snmp-server community "public" ro',
          'router rip',
          'exit',
          'router ospf',
          'exit',
          'ipv6 router ospf',
          'exit',
          'exit']),

    h2('9.2 Common Layer 2 Configuration Baseline'),
    code(['(NoID) # configure',
          '(NoID) (Config)# vlan 10,20',
          '(NoID) (Config)# interface 0/1',
          '(NoID) (Interface 0/1)# switchport mode access',
          '(NoID) (Interface 0/1)# switchport access vlan 10',
          '(NoID) (Interface 0/1)# exit',
          '(NoID) (Config)# interface 0/25',
          '(NoID) (Interface 0/25)# media-type fiber10g',
          '(NoID) (Interface 0/25)# switchport mode trunk',
          '(NoID) (Interface 0/25)# switchport trunk allowed vlan 10,20',
          '(NoID) (Interface 0/25)# exit',
          '(NoID) (Config)# spanning-tree mode mst',
          '(NoID) (Config)# write memory']),

    h2('9.3 Layer 3 SVI and Static Route'),
    code(['(NoID) # configure',
          '(NoID) (Config)# vlan 10',
          '(NoID) (Config)# vlan routing 10',
          '(NoID) (Config)# interface vlan 10',
          '(NoID) (Interface vlan 10)# ip address 192.168.3.1 '
          '255.255.255.0',
          '(NoID) (Interface vlan 10)# exit',
          '(NoID) (Config)# ip routing',
          '(NoID) (Config)# ip route 0.0.0.0 0.0.0.0 192.168.3.254',
          '(NoID) (Config)# write memory']),

    h2('9.4 Management Security Hardening'),
    code(['(NoID) # configure',
          '(NoID) (Config)# username admin privilege 15 password '
          '<new-password>',
          '(NoID) (Config)# line console',
          '(NoID) (Config-line)# session-timeout 10',
          '(NoID) (Config-line)# exit',
          '(NoID) (Config)# line ssh',
          '(NoID) (Config-line)# transport input ssh',
          '(NoID) (Config-line)# exit',
          '(NoID) (Config)# clock timezone 8 CST',
          '(NoID) (Config)# sntp client',
          '(NoID) (Config)# sntp server 192.168.3.5',
          '(NoID) (Config)# write memory']),
    note('The *privilege* and *password* parameters in the `username` line '
         'are to be verified on the device.'),

    h2('9.5 PoE Power Management Baseline'),
    code(['(NoID) # configure',
          '(NoID) (Config)# poe power limit class-based',
          '(NoID) (Config)# poe usagethreshold 90',
          '(NoID) (Config)# poe traps',
          '(NoID) (Config)# poe auto-reset min-packets 1000',
          '(NoID) (Config)# poe auto-reset period 5',
          '(NoID) (Config)# write memory',
          '(NoID) # show poe',
          '(NoID) # show poe port configuration interface all']),
    p('The following example shows the interface-level PoE watchdog:'),
    code(WATCHDOG_EX),
])

REMOVED = ['icos-show', 'linuxsh', 'bcmsh', 'application', 'mail-server',
           'vxlan', 'nvgre', 'mplsd', 'openflow', 'vpc', 'peer-keepalive',
           'fip-snooping', 'priority-flow-control', 'qcn', 'fec', 'fhrp',
           'watchdog', 'track', 'dying-gasp', 'bst', 'bhd', 'fpti',
           'cut-through', 'port-locator', 'mirror', 'smonitor',
           'reflector-port', 'erspan-id', 'police-*', 'traffic-shape',
           'traffic-class-group', 'serviceport (series)', 'system urpf',
           'management access-class', 'system-mac', 'system-priority',
           'mac-address-table limit', 'task/taskgroup/usergroup']

ADDED = ['erps', 'loop-protect', 'media-redundancy', 'oam', 'auto-voip',
         'voice', 'bandwidth-control', 'mac-authentication', 'selftest',
         'autostate', 'media-type', 'cablestatus', 'fiber-ports', 'sdm',
         'slot', 'service', 'ntp', 'snmp', 'access', 'save',
         'configure (previously configuration)',
         'poe (PoE management, new in the firmware, including the '
         'interface-level poe manual, poe timer, and poe watchdog)']

CHANGED = [
    ['Renamed command', 'configuration', 'configure'],
    ['Renamed command', 'serviceport ip', 'network parms'],
    ['Renamed command', 'mirror', 'monitor session'],
    ['Syntax change', 'ACL commands',
     'The ACL is a single line that carries its own sequence number.'],
    ['Syntax change', 'SVI configuration',
     '`vlan routing` is required before the SVI can be configured.'],
]

S10 = sec('Section 10',
          'Differences from ICOS CLI Command Reference 3.3.1',
          'Differences from ICOS CLI Command Reference 3.3.1', [
    p('This appendix lists the differences between this manual (ICOS CLI '
      'Command Reference 3.3.2, Revision A) and the previous release, ICOS '
      'CLI Command Reference 3.3.1.'),
    table('Differences at a Glance', ['Category', 'Commands'],
          [['Removed -- no longer documented in this manual',
            ', '.join(REMOVED) + ', and others'],
           ['Added -- not present in the previous release',
            ', '.join(ADDED)]],
          [0.26, 0.74], ['sans_b', 'mono']),
    table('Renamed Commands and Syntax Changes',
          ['Change', 'ICOS CLI Command Reference 3.3.1', 'This manual'],
          CHANGED, [0.16, 0.30, 0.54], ['sans', 'mono', 'sans']),
])
