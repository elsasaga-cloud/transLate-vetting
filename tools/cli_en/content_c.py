# -*- coding: utf-8 -*-
"""Section 3 (Global Config) -- source pages 8-14."""
from model import sec, h2, h3, p, bul, note, rows, ex, table

OTHER_GLOBAL = ('aaa access acl-trapflags authorization auto-negotiate '
                'auto-voip bfd bootpdhcprelay bridge capture cpu-traffic '
                'crypto deleteport dhcp do dos-control dot1x dvlan-tunnel '
                'environment erps errdisable feature file flowcontrol isdp '
                'link lldp loop-protect mbuf media-redundancy memory mvr oam '
                'passwords policy-map port-security process protocol radius '
                'random-detect rmon route-map router sdm service '
                'service-policy set sflow shutdown slot snmp snmptrap speed '
                'stats switchport tacacs-server time-range udld voice').split()

S3 = sec('Section 3', 'Global Config Commands', 'Global Config Commands', [
    p('Enter this mode with the `configure` command from Privileged EXEC mode. '
      'The prompt changes to `(NoID) (Config)#`.'),

    h3('vlan'),
    p('Use this command to create VLANs. A single VLAN ID, a range '
      '(*a*-*b*), and a comma-separated list are all accepted.'),
    rows([('Format', 'vlan <vlan-list>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# vlan 10,20']),

    h3('vlan routing'),
    p('Use this command to enable Layer 3 routing for the specified VLAN. This '
      'is a prerequisite for the SVI of that VLAN.'),
    rows([('Format', 'vlan routing <vlan-id>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# vlan routing 10']),

    h3('interface'),
    p('Use this command to enter Interface Config mode. Ports accept a '
      'comma-separated list and a `-` range; logical interfaces are selected '
      'with the `lag`, `loopback`, `tunnel`, and `vlan` keywords.'),
    rows([('Format', 'interface {<slot/port> | lag <n> | loopback <n> | '
                     'tunnel <n> | vlan <1-4094>}', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# interface 0/1-0/8']),

    h3('ip address (Interface Config)'),
    p('Use this command to configure an IP address for an interface (SVI, '
      'loopback, or lag). An SVI requires `vlan routing` first.'),
    rows([('Format', 'ip address <ipaddr> <netmask>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface vlan 10)# ip address 192.168.3.1 255.255.255.0']),

    h3('ip default-gateway'),
    p('Use this command to configure the global default gateway, which is used '
      'for management in Layer 2 mode.'),
    rows([('Format', 'ip default-gateway <ipaddr>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# ip default-gateway 192.168.3.1']),

    h3('ip route'),
    p('Use this command to create or delete a static route.'),
    rows([('Format', 'ip route <networkaddr> <netmask> <nexthop>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# ip route 0.0.0.0 0.0.0.0 192.168.3.1']),

    h3('ip routing'),
    p('Use this command to enable the global IP routing switch.'),
    rows([('Format', 'ip routing', 'mono'), ('Mode', 'Global Config', 'sans')]),

    h3('ip / ipv6'),
    p('The remaining IP and IPv6 parameters (DHCP, multicast, VRRP, helper, '
      'ACL attachment, and so on) are expanded from the `ip ?` and `ipv6 ?` '
      'subcommand lists. The second-level commands are documented in '
      'Section 7.'),
    rows([('Format', 'ip <keyword>', 'mono'),
          ('Format', 'ipv6 <keyword>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('arp'),
    p('Use this command to configure the ARP parameters, including static ARP '
      'entries, aging, and DAI.'),
    rows([('Format', 'arp {<ipaddr> <mac> <intf> | timeout <seconds> | '
                     'retries <n> | cachesize <n> | access-list <name>}',
           'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# arp timeout 1200']),

    h3('spanning-tree'),
    p('Use this command to enable the spanning tree.'),
    rows([('Format', 'spanning-tree', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('spanning-tree mode'),
    p('Use this command to select the spanning tree mode.'),
    rows([('Default', 'mst (the mode in use on this device)', 'sans'),
          ('Format', 'spanning-tree mode {stp | rstp | mst}', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# spanning-tree mode mst']),

    h3('spanning-tree configuration name'),
    p('Use this command to set the MST region name. All devices in the same '
      'region must use the same name.'),
    rows([('Format', 'spanning-tree configuration name "<name>"', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# spanning-tree configuration name "RTL8372N"']),

    h3('spanning-tree mst'),
    p('Use this command to create an MST instance or to map VLANs to an '
      'instance.'),
    rows([('Format', 'spanning-tree mst instance <id>', 'mono'),
          ('Format', 'spanning-tree mst vlan <instance> <vlan-list>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# spanning-tree mst vlan 1 10']),

    h3('spanning-tree Timers and Protection'),
    p('Use these commands to set the forwarding delay, the aging time, the hop '
      'count, the transmit parameters, and the BPDU protection.'),
    rows([('Format', 'spanning-tree forward-time <4-30>', 'mono'),
          ('Format', 'spanning-tree max-age <6-40>', 'mono'),
          ('Format', 'spanning-tree max-hops <n>', 'mono'),
          ('Format', 'spanning-tree transmit hold-count <n>', 'mono'),
          ('Format', 'spanning-tree bpdufilter | bpduguard', 'mono'),
          ('Format', 'spanning-tree backbonefast | uplinkfast', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# spanning-tree bpduguard']),

    h3('snmp-server community'),
    p('Use this command to set the SNMP community name and to enable SNMP.'),
    note('The read/write permission parameters are to be verified on the '
         'device.'),
    rows([('Format', 'snmp-server community <1-20 characters> [ro|rw]',
           'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# snmp-server community public ro']),

    h3('snmp-server host'),
    p('Use this command to specify the host that receives SNMP traps.'),
    rows([('Format', 'snmp-server host <ipaddr|ipv6addr|hostname>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# snmp-server host 192.168.3.30']),

    h3('snmp-server (Other Subcommands)'),
    p('Use these commands to configure the system information, the traps, and '
      'the SNMPv3 users, groups, and views.'),
    rows([('Format', 'snmp-server {sysname | location | contact} <text>',
           'mono'),
          ('Format', 'snmp-server enable traps', 'mono'),
          ('Format', 'snmp-server user <name> <group> v3 ...', 'mono'),
          ('Format', 'snmp-server group <name> v3 {priv|auth|noauth}', 'mono'),
          ('Format', 'snmp-server view <name> ...', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('logging host'),
    p('Use this command to configure the syslog server.'),
    rows([('Format', 'logging host <ipaddr|hostname>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# logging host 192.168.3.30']),

    h3('logging (Other Subcommands)'),
    p('Use these commands to configure the logging severity, the logging '
      'destinations, and the audit logging.'),
    rows([('Format', 'logging console <level>', 'mono'),
          ('Format', 'logging buffered <level>', 'mono'),
          ('Format', 'logging persistent', 'mono'),
          ('Format', 'logging syslog', 'mono'),
          ('Format', 'logging cli-command', 'mono'),
          ('Format', 'logging protocol {1|2}', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# logging console error']),

    h3('username'),
    p('Use this command to configure a management user account.'),
    rows([('Format', 'username <name> [privilege <n>] [password <pw>]',
           'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# username admin privilege 15 password admin']),

    h3('line'),
    p('Use this command to enter Line Config mode for the console, the telnet, '
      'or the ssh line.'),
    rows([('Format', 'line {console | telnet | ssh}', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# line console']),

    h3('clock set / timezone'),
    p('Use these commands to set the system time and the time zone. For China, '
      'use `timezone 8 CST`.'),
    rows([('Format', 'clock set <hh:mm:ss> <month> <day> <year>', 'mono'),
          ('Format', 'clock timezone <offset> <zone>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# clock timezone 8 CST']),

    h3('sntp / ntp'),
    p('Use these commands to configure network time synchronization.'),
    rows([('Format', 'sntp client', 'mono'),
          ('Format', 'sntp server <ipaddr>', 'mono'),
          ('Format', 'ntp client <parameters>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# sntp server 192.168.3.5']),

    h3('access-list'),
    p('Use this command to configure an IP standard or extended ACL in the '
      'single-line numbered form.'),
    rows([('Format', 'access-list {<1-99>|<100-199>} <sequence-number> '
                     '{permit|deny|remark} ...', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# access-list 101 permit ip any any']),

    h3('mac access-list'),
    p('Use this command to configure a MAC extended ACL.'),
    rows([('Format', 'mac access-list extended <name>', 'mono'),
          ('Format', 'mac access-list resequence', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('class-map / policy-map'),
    p('Use these commands to configure the DiffServ classes and policies.'),
    rows([('Format', 'class-map {match-all} <name>', 'mono'),
          ('Format', 'policy-map <name> {in|out}', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('classofservice / cos-queue / diffserv'),
    p('Use these commands to configure the QoS trust mode, the queues, and the '
      'DiffServ switch.'),
    rows([('Format', 'classofservice trust {dot1p | ip-dscp | untrusted}',
           'mono'),
          ('Format', 'classofservice dot1p-mapping <prio> <queue>', 'mono'),
          ('Format', 'classofservice ip-dscp-mapping <dscp> <tc>', 'mono'),
          ('Format', 'cos-queue <parameters>', 'mono'),
          ('Format', 'diffserv', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('monitor session'),
    p('Use this command to configure a port mirroring session.'),
    rows([('Format', 'monitor session <1-4>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('storm-control / bandwidth-control'),
    p('Use `storm-control` for global storm suppression and '
      '`bandwidth-control` for per-interface rate limiting.'),
    rows([('Format', 'storm-control {broadcast | multicast | unicast}',
           'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('mac address-table / macfilter'),
    p('Use these commands to configure the static MAC address table and MAC '
      'filtering.'),
    rows([('Format', 'mac address-table static <mac> vlan <id> interface '
                     '<intf>', 'mono'),
          ('Format', 'macfilter <mac> vlan <id>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('port-channel / port lacpmode'),
    p('Use these commands to configure the link aggregation groups and the '
      'global LACP parameters.'),
    rows([('Format', 'port-channel <parameters>', 'mono'),
          ('Format', 'port lacpmode {enable|disable} all', 'mono'),
          ('Format', 'port lacptimeout <value>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('poe'),
    p('Use the `poe` commands to manage PoE power supply: an external PoE '
      'module, 24 PoE ports 0/1 to 0/24, and a total power budget of 2336 W.'),
    note('On the device from which this information was collected, the PSE '
         'state is OFF and the power-supply function is not enabled.'),

    h3('poe auto-reset'),
    p('Use this command to configure the automatic reset of the PoE ports: '
      'when the number of packets received within the statistics period falls '
      'below the threshold, the PoE supply of the port is reset '
      'automatically.'),
    rows([('Format', 'poe auto-reset min-packets <10-1000000>', 'mono'),
          ('Format', 'poe auto-reset period <0-10000>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# poe auto-reset min-packets 1000',
        '(NoID) (Config)# poe auto-reset period 5']),
    p('The unit of *period* is minutes. A value of `0` disables the '
      'auto-reset function.'),

    h3('poe high-power'),
    p('Use this command to set the PoE high-power mode (802.3af, 802.3at, or '
      '802.3bt).'),
    rows([('Format', 'poe high-power {dot3af | dot3at | dot3bt}', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# poe high-power dot3at']),
    note('Collected on the device: `dot3bt` is listed in the help output, but '
         'committing it returns the error '
         '`Poe High-Power mode must be <legacy/pre-dot3at/dot3at>`. The '
         'firmware help text and the actual validation appear to be '
         'inconsistent, so verify the behavior on the device before use.'),

    h3('poe power limit'),
    p('Use this command to configure the power limit mode of the PoE ports.'),
    rows([('Format', 'poe power limit class-based', 'mono'),
          ('Format', 'poe power limit none', 'mono'),
          ('Format', 'poe power limit user-defined <3000-90000>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# poe power limit user-defined 30000']),
    p('The unit of *user-defined* is mW. The range is 3000 to 90000 mW '
      '(3 to 90 W).'),

    h3('poe traps'),
    p('Use this command to enable the PoE alarm traps.'),
    rows([('Format', 'poe traps', 'mono'), ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# poe traps']),

    h3('poe usagethreshold'),
    p('Use this command to configure the alarm threshold for the total PoE '
      'power usage.'),
    rows([('Format', 'poe usagethreshold <1-100>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),
    ex(['(NoID) (Config)# poe usagethreshold 90']),

    h3('Other Global Config Commands'),
    p('The parameters of the following commands are expanded from the '
      '`command ?` subcommand list: '
      + ', '.join('`%s`' % c for c in OTHER_GLOBAL) + '.'),
])
