# -*- coding: utf-8 -*-
"""Section 4 (Interface Config) -- source pages 14-20."""
from model import sec, h2, h3, p, bul, note, rows, ex, table

OTHER_INTF = ['auto-voip', 'bfd', 'dhcp', 'do', 'dvlan-tunnel',
              'encapsulation', 'interface', 'ip', 'ipv6', 'isdp', 'link',
              'llpf', 'mac', 'mac-authentication', 'macfilter', 'mode', 'mvr',
              'oam', 'port', 'protocol vlan', 'rmon', 'set', 'sflow', 'show',
              'snmp', 'snmp-server', 'stats', 'udld', 'vlan (mapping)',
              'voice vlan']

S4 = sec('Section 4', 'Interface Config Commands', 'Interface Config Commands', [
    p('Enter this mode with `configure` followed by `interface 0/1`. Ports '
      '0/1 to 0/24 are 1G electrical ports; ports 0/25 to 0/28 are 10G SFP+ '
      'fiber ports.'),

    h3('description'),
    p('Use this command to add a description to the interface.'),
    rows([('Format', 'description <text>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# description "Uplink-to-Core"']),

    h3('shutdown / no shutdown'),
    p('Use `shutdown` to disable the port and `no shutdown` to enable it.'),
    rows([('Format', 'shutdown', 'mono'), ('Format', 'no shutdown', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# shutdown']),

    h3('speed'),
    p('Use this command to set the port speed and the auto-negotiation '
      'behavior.'),
    rows([('Format', 'speed {10 | 100 | 1000 | 10G | auto-detect | auto-neg}',
           'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# speed 1000']),

    h3('auto-negotiate'),
    p('Use this command to enable auto-negotiation, and its `no` form to '
      'disable it.'),
    rows([('Format', 'auto-negotiate', 'mono'),
          ('Format', 'no auto-negotiate', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),

    h3('media-type'),
    p('Use this command to select the optical module or DAC type of a 10G '
      'port. If the selection is wrong, the port does not come up.'),
    rows([('Format', 'media-type {sfp-fiber | fiber10g | dac50cm | dac100cm | '
                     'dac300cm | dac500cm}', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/25)# media-type fiber10g']),

    h3('mtu'),
    p('Use this command to set the MTU of the interface.'),
    rows([('Format', 'mtu <1500-12270>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# mtu 9216']),

    h3('flowcontrol'),
    p('Use this command to set symmetric or asymmetric 802.3x flow control.'),
    rows([('Format', 'flowcontrol {symmetric | asymmetric}', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# flowcontrol symmetric']),

    h3('load-interval'),
    p('Use this command to set the interval over which the utilization '
      'statistics are collected.'),
    rows([('Format', 'load-interval <30-600>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),

    h3('switchport mode'),
    p('Use this command to set the Layer 2 mode of the port.'),
    rows([('Format', 'switchport mode {access | trunk | general | '
                     'private-vlan}', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# switchport mode trunk']),

    h3('switchport access vlan'),
    p('Use this command to assign an access port to a VLAN.'),
    rows([('Format', 'switchport access vlan <vlan-id>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# switchport access vlan 10']),

    h3('switchport trunk'),
    p('Use these commands to set the VLANs that a trunk port forwards and the '
      'native VLAN of the trunk.'),
    rows([('Format', 'switchport trunk allowed vlan {<vlan-list>|add <vlan>|'
                     'remove <vlan>|all}', 'mono'),
          ('Format', 'switchport trunk native vlan <vlan-id>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# switchport trunk allowed vlan 10,20']),

    h3('switchport protected'),
    p('Use this command to enable port protection, which isolates the '
      'protected ports from each other within the same VLAN.'),
    rows([('Format', 'switchport protected', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),

    h3('vlan pvid / participation / tagging / acceptframe'),
    p('Use these commands to configure the underlying 802.1Q parameters of the '
      'port.'),
    rows([('Format', 'vlan pvid <1-4094>', 'mono'),
          ('Format', 'vlan participation {include | exclude | auto} '
                     '<vlan-list>', 'mono'),
          ('Format', 'vlan tagging <vlan-list>', 'mono'),
          ('Format', 'vlan acceptframe {all | vlanonly | admituntaggedonly}',
           'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# vlan pvid 10']),

    h3('spanning-tree (Port Level)'),
    p('Use these commands to configure the spanning tree parameters of the '
      'port.'),
    rows([('Format', 'spanning-tree port mode', 'mono'),
          ('Format', 'spanning-tree edgeport', 'mono'),
          ('Format', 'spanning-tree auto-edge', 'mono'),
          ('Format', 'spanning-tree cost <n>', 'mono'),
          ('Format', 'spanning-tree port-priority <0-240>', 'mono'),
          ('Format', 'spanning-tree guard {loop | root | none}', 'mono'),
          ('Format', 'spanning-tree bpdufilter enable|disable', 'mono'),
          ('Format', 'spanning-tree bpduflood', 'mono'),
          ('Format', 'spanning-tree tcnguard', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# spanning-tree edgeport']),

    h3('port-security'),
    p('Use these commands to configure MAC address locking and port security.'),
    rows([('Format', 'port-security', 'mono'),
          ('Format', 'port-security max-dynamic <n>', 'mono'),
          ('Format', 'port-security max-static <n>', 'mono'),
          ('Format', 'port-security mac-address <mac>', 'mono'),
          ('Format', 'port-security violation {protect | restrict | '
                     'shutdown}', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# port-security violation shutdown']),

    h3('dot1x'),
    p('Use these commands to configure 802.1X port-based authentication.'),
    rows([('Format', 'dot1x port-control {auto | force-authorized | '
                     'force-unauthorized}', 'mono'),
          ('Format', 'dot1x pae {authenticator | supplicant}', 'mono'),
          ('Format', 'dot1x max-users <n>', 'mono'),
          ('Format', 'dot1x max-req <n>', 'mono'),
          ('Format', 'dot1x guest-vlan <vlan-id>', 'mono'),
          ('Format', 'dot1x mac-auth-bypass', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# dot1x port-control auto']),

    h3('storm-control'),
    p('Use this command to configure port storm suppression.'),
    note('The unit of the threshold (pps or kbps) is to be verified on the '
         'device.'),
    rows([('Format', 'storm-control {broadcast | multicast | unicast} '
                     '[level <n>] [rate <n>] [action {shutdown|drop}]',
           'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# storm-control broadcast level 1000']),

    h3('bandwidth-control'),
    p('Use this command to rate-limit the port in the ingress or the egress '
      'direction.'),
    note('The unit of the rate is to be verified on the device.'),
    rows([('Format', 'bandwidth-control {ingress | egress} <rate>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# bandwidth-control ingress 100000']),

    h3('addport / deleteport / lacp'),
    p('Use these commands to manage the members of a link aggregation group '
      'and the LACP parameters of the port.'),
    rows([('Format', 'addport <lag-id>', 'mono'),
          ('Format', 'deleteport <lag-id>', 'mono'),
          ('Format', 'lacp {actor | admin | collector | partner} <parameters>',
           'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# addport 1']),

    h3('lldp'),
    p('Use these commands to configure the LLDP parameters of the port.'),
    rows([('Format', 'lldp {transmit | receive}', 'mono'),
          ('Format', 'lldp notification', 'mono'),
          ('Format', 'lldp portid-subtype {mac-address | interface-name}',
           'mono'),
          ('Format', 'lldp transmit-mgmt', 'mono'),
          ('Format', 'lldp transmit-tlv <tlv>', 'mono'),
          ('Format', 'lldp med <parameters>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# lldp transmit']),

    h3('ip access-group / mac access-group'),
    p('Use these commands to attach an IP ACL or a MAC ACL to the interface.'),
    rows([('Format', 'ip access-group <acl> {in | out}', 'mono'),
          ('Format', 'mac access-group <name> in', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),

    h3('routing / autostate / dampening / loopback'),
    p('Use these commands to control the Layer 3 participation of the '
      'interface, the state tracking of an SVI, link dampening, and the '
      'loopback test.'),
    rows([('Format', 'routing', 'mono'), ('Format', 'autostate', 'mono'),
          ('Format', 'dampening', 'mono'), ('Format', 'loopback', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),

    h3('classofservice / cos-queue / service-policy / random-detect'),
    p('Use these commands to configure the QoS of the port.'),
    rows([('Format', 'classofservice trust {dot1p | ip-dscp | untrusted}',
           'mono'),
          ('Format', 'cos-queue <parameters>', 'mono'),
          ('Format', 'service-policy {in|out} <policy>', 'mono'),
          ('Format', 'random-detect', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),

    h3('poe (Interface Level)'),
    p('Use these commands to configure the PoE power supply from Interface '
      'Config mode.'),
    rows([('Format', 'poe auto-reset enable', 'mono'),
          ('Format', 'poe high-power {dot3af | dot3at | dot3bt}', 'mono'),
          ('Format', 'poe manual power-on', 'mono'),
          ('Format', 'poe power limit {class-based | none | user-defined '
                     '<3000-90000>}', 'mono'),
          ('Format', 'poe timer schedule <name>', 'mono'),
          ('Format', 'poe watchdog {enable | detect-mode {arp|icmp|tcping} | '
                     'interval <5-300> | failure-count <3-15> | start-delay '
                     '<10-100000> | off-delay <1-600> | ip <ipaddr>}', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),

    h3('poe auto-reset'),
    p('Use this command to enable the automatic PoE reset of this port.'),
    rows([('Format', 'poe auto-reset enable', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# poe auto-reset enable']),

    h3('poe high-power'),
    p('Use this command to set the PoE high-power mode of this port.'),
    rows([('Format', 'poe high-power {dot3af | dot3at | dot3bt}', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# poe high-power dot3at']),
    note('Collected on the device: committing `dot3bt` returns the error '
         '`Could not enable PoE high power mode on PoE port 0/1.` Verify the '
         'port support on the device.'),

    h3('poe manual power-on'),
    p('Use this command to force the PSE power output of this port on '
      'manually.'),
    rows([('Format', 'poe manual power-on', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# poe manual power-on']),
    note('To undo the configuration use `no poe`, which removes all PoE '
         'configuration of the interface. `no poe manual` is not supported: '
         'it returns `Invalid input`.'),

    h3('poe power limit'),
    p('Use this command to configure the power limit mode of this port.'),
    rows([('Format', 'poe power limit {class-based | none | user-defined '
                     '<3000-90000>}', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# poe power limit user-defined 30000']),
    p('The unit of *user-defined* is mW. The range is 3000 to 90000 mW '
      '(3 to 90 W).'),

    h3('poe timer schedule'),
    p('Use this command to attach a time schedule to the PoE supply of this '
      'port. The command is used together with `time-range`.'),
    rows([('Format', 'poe timer schedule <name>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    ex(['(NoID) (Interface 0/1)# poe timer schedule work-hours']),

    h3('poe watchdog'),
    p('Use these commands to configure the PoE watchdog. The watchdog probes a '
      'remote IP address periodically; after the number of consecutive '
      'failures reaches the threshold it powers the port off and back on, '
      'which restarts the powered device.'),
    rows([('Format', 'poe watchdog enable', 'mono'),
          ('Format', 'poe watchdog detect-mode {arp | icmp | tcping}', 'mono'),
          ('Format', 'poe watchdog ip <ipaddr>', 'mono'),
          ('Format', 'poe watchdog interval <5-300>', 'mono'),
          ('Format', 'poe watchdog failure-count <3-15>', 'mono'),
          ('Format', 'poe watchdog start-delay <10-100000>', 'mono'),
          ('Format', 'poe watchdog off-delay <1-600>', 'mono'),
          ('Mode', 'Interface Config', 'sans')]),
    table('poe watchdog Parameters', ['Parameter', 'Description'],
          [['interval', 'The probe interval, in seconds.'],
           ['failure-count', 'The threshold for consecutive probe failures.'],
           ['start-delay',
            'The time to wait before the probe period starts, in seconds.'],
           ['off-delay', 'The power-off duration, in seconds.']],
          [0.24, 0.76], ['mono', 'sans']),
    ex(['(NoID) (Interface 0/1)# poe watchdog enable',
        '(NoID) (Interface 0/1)# poe watchdog detect-mode icmp',
        '(NoID) (Interface 0/1)# poe watchdog ip 192.168.3.50',
        '(NoID) (Interface 0/1)# poe watchdog interval 30',
        '(NoID) (Interface 0/1)# poe watchdog failure-count 3']),

    h3('Other Interface Commands'),
    p('The parameters of the following commands are expanded from the '
      '`command ?` subcommand list: '
      + ', '.join('`%s`' % c for c in OTHER_INTF) + '.'),
])
