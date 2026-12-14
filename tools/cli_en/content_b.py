# -*- coding: utf-8 -*-
"""Section 1 (User EXEC) and Section 2 (Privileged EXEC) -- source pages 1-7."""
from model import sec, h2, h3, h4, p, bul, note, rows, ex, table

S1 = sec('Section 1', 'User EXEC Commands', 'User EXEC Commands', [
    p('The commands in this section are available at the `(NoID) >` prompt. '
      'They provide a read-only subset of the switch information plus the '
      'commands that change the state of the current session.'),

    h3('enable'),
    p('Use this command to enter Privileged EXEC mode. The prompt changes from '
      '`>` to `#`. No enable password is configured on this device, so the '
      'command enters Privileged EXEC mode directly.'),
    rows([('Format', 'enable', 'mono'), ('Mode', 'User EXEC', 'sans')]),
    ex(['(NoID) > enable', '(NoID) #']),

    h3('show'),
    p('Use this command to display switch information. User EXEC mode provides '
      'a read-only subset only; the complete set of queries is available in '
      'Privileged EXEC mode.'),
    rows([('Format', 'show <keyword>', 'mono'),
          ('Mode', 'User EXEC / Privileged EXEC', 'sans')]),
    ex(['(NoID) # show version']),

    h3('ping'),
    p('Use this command to send ICMP echo packets to test connectivity.'),
    rows([('Format', 'ping <ipaddr>', 'mono'),
          ('Mode', 'User EXEC / Privileged EXEC', 'sans')]),
    ex(['(NoID) > ping 192.168.3.1']),

    h3('telnet'),
    p('Use this command to start a telnet session from this device to a remote '
      'host.'),
    rows([('Format', 'telnet <ipaddr>', 'mono'),
          ('Mode', 'User EXEC / Privileged EXEC', 'sans')]),
    ex(['(NoID) > telnet 192.168.3.1']),

    h3('password'),
    p('Use this command to change the password of the current account '
      'interactively. The CLI prompts you for the new password and then for a '
      'confirmation of the new password. If the two entries do not match, the '
      'change does not take effect.'),
    rows([('Format', 'password', 'mono'), ('Mode', 'User EXEC', 'sans')]),
    ex(['(NoID) > password', 'Enter new password:', 'Confirm new password:']),

    h3('help'),
    p('Use this command to display the special keys (keyboard shortcuts) that '
      'the CLI supports.'),
    rows([('Format', 'help', 'mono'), ('Mode', 'User EXEC', 'sans')]),

    h3('logout / quit'),
    p('Use these commands to end the current session. Unsaved changes are '
      'lost.'),
    rows([('Format', 'logout', 'mono'), ('Format', 'quit', 'mono'),
          ('Mode', 'User EXEC', 'sans')]),
])

S2 = sec('Section 2', 'Privileged EXEC Commands', 'Privileged EXEC Commands', [
    p('The commands in this section are available at the `(NoID) #` prompt. '
      'Enter this mode from User EXEC mode with the `enable` command.'),

    h3('configure'),
    p('Use this command to enter Global Config mode.'),
    rows([('Format', 'configure', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # configure', '(NoID) (Config)#']),

    h3('terminal length'),
    p('Use this command to set the number of lines that the current terminal '
      'displays per page. Set the value to `0` to disable pagination.'),
    rows([('Format', 'terminal length <lines>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # terminal length 0']),

    h3('show'),
    p('Use this command to display switch options, status, and configuration. '
      'See Section 8.'),
    rows([('Format', 'show <keyword>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('hostname'),
    p('Use this command to change the system hostname. The change takes effect '
      'immediately in the prompt and in the SNMP *sysName* object.'),
    rows([('Format', 'hostname <name>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # hostname -SW1']),

    h3('save / write'),
    p('Use these commands to write the running configuration to NVRAM so that '
      'it is saved permanently.'),
    rows([('Format', 'save configuration', 'mono'),
          ('Format', 'write memory', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # write memory']),

    h3('copy'),
    p('Use this command to upload or download files such as images, '
      'configurations, scripts, and logs. The supported protocols are `tftp`, '
      '`ftp`, `scp`, `sftp`, `xmodem`, `ymodem`, and `zmodem`.'),
    rows([('Format', 'copy <source> <destination>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # copy nvram:startup-config tftp://192.168.3.100/sw1.cfg']),

    h3('reload'),
    p('Use this command to restart the switch. All traffic is interrupted.'),
    rows([('Format', 'reload', 'mono'), ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # reload']),

    h3('clear / erase'),
    p('The `clear` command restores the factory-default configuration. The '
      '`erase` command erases a configuration file.'),
    note('Neither operation is reversible. Back up the configuration before '
         'you run them.'),
    rows([('Format', 'clear', 'mono'), ('Format', 'erase <file>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # erase startup-config']),

    h3('delete'),
    p('Use this command to delete an image or a language pack file.'),
    rows([('Format', 'delete <file>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # delete image2']),

    h3('dir'),
    p('Use this command to display the directory information of flash and '
      'NVRAM.'),
    rows([('Format', 'dir', 'mono'), ('Mode', 'Privileged EXEC', 'sans')]),

    h3('boot / filedescr / update'),
    p('The `boot` command specifies the image to use at the next startup. The '
      '`filedescr` command adds a description to an image. The `update` '
      'command updates the bootloader from the current image.'),
    note('`update` is a high-risk operation. Do not run it casually on a '
         'production device.'),
    rows([('Format', 'boot <image>', 'mono'),
          ('Format', 'filedescr <file> <text>', 'mono'),
          ('Format', 'update', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('debug'),
    p('Use this command to configure the debugging switches. Debugging '
      'produces a large volume of output and consumes CPU, so turn it off as '
      'soon as you have finished.'),
    rows([('Format', 'debug <flag>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # no debug all']),

    h3('cablestatus'),
    p('Use this command to run copper-cable TDR diagnostics for wire-map and '
      'break location. The command is valid on electrical ports only.'),
    rows([('Format', 'cablestatus <slot/port>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('capture'),
    p('Use this command to enable packet capture on the CPU.'),
    rows([('Format', 'capture <parameters>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('disconnect'),
    p('Use this command to close other remote console sessions.'),
    rows([('Format', 'disconnect', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('enable password'),
    p('Use this command to set the password that is required to enter '
      'Privileged EXEC mode.'),
    rows([('Format', 'enable password <password>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('script'),
    p('Use this command to validate, apply, delete, list, or show a '
      'configuration script.'),
    rows([('Format', 'script {validate | apply | delete | list | show} '
                     '<script>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # script validate baseline.cfg']),

    h3('selftest'),
    p('Use this command to run the system self-test.'),
    rows([('Format', 'selftest', 'mono'), ('Mode', 'Privileged EXEC', 'sans')]),

    h3('set'),
    p('Use this command to set router parameters.'),
    rows([('Format', 'set <parameters>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('udld reset'),
    p('Use this command to restore an interface that UDLD has shut down.'),
    rows([('Format', 'udld reset', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('traceroute'),
    p('Use this command to trace the route to a destination.'),
    rows([('Format', 'traceroute <ipaddr>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('ping / telnet'),
    p('These commands behave as they do in User EXEC mode. See Section 1.'),

    h3('release / renew'),
    p('In a DHCP deployment, use `release` to release the management address '
      'and `renew` to renew its lease.'),
    rows([('Format', 'release', 'mono'), ('Format', 'renew', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('network parms'),
    p('Use this command to set the management IP address, the subnet mask, and '
      'the default gateway. Use the `none` parameter to clear the address.'),
    note('Changing the address disconnects the current telnet session.'),
    rows([('Format', 'network parms {<ipaddr> <netmask> [gateway] | none}',
           'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # network parms 192.168.3.246 255.255.255.0 192.168.3.1']),

    h3('network protocol'),
    p('Use this command to select the protocol that the switch uses to obtain '
      'its management address. The `dhcp` choice can carry an optional '
      '`client-id`.'),
    rows([('Default', 'dhcp', 'sans'),
          ('Format', 'network protocol {none | bootp | dhcp [client-id]}',
           'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
    ex(['(NoID) # network protocol none']),

    h3('network mac-address'),
    p('Use this command to set the locally administered MAC address. The U/L '
      'bit must be 1, and the second character of the address must be 2, 6, A, '
      'or E.'),
    rows([('Format', 'network mac-address <macaddr>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('network mac-type'),
    p('Use this command to select whether the switch uses the burned-in MAC '
      'address or the locally administered MAC address.'),
    rows([('Default', 'burnedin', 'sans'),
          ('Format', 'network mac-type {local | burnedin}', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('network mgmt_vlan'),
    p('Use this command to set the management VLAN.'),
    rows([('Format', 'network mgmt_vlan <vlan-id>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('network ipv6'),
    p('Use this command to configure the IPv6 parameters of the system network '
      'port.'),
    rows([('Format', 'network ipv6 <parameters>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('snmp-server / sshcon / telnetcon'),
    p('These are the connection-parameter entry points that are visible in '
      'Privileged EXEC mode. For the detailed configuration, see Section 3.'),
    rows([('Format', 'snmp-server <parameters>', 'mono'),
          ('Format', 'sshcon {maxsessions | timeout} <value>', 'mono'),
          ('Format', 'telnetcon {maxsessions | timeout} <value>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),

    h3('vlan'),
    p('The help text still lists `vlan database`, which is a leftover from a '
      'previous release. To create a VLAN, use `vlan <vlan-list>` in Global '
      'Config mode.'),
    rows([('Format', 'vlan <vlan-list>', 'mono'),
          ('Mode', 'Global Config', 'sans')]),

    h3('arp / dot1x / ip'),
    p('These are the Privileged EXEC entry points. See the corresponding '
      'sections for the detailed configuration.'),
    rows([('Format', 'arp <parameters>', 'mono'),
          ('Format', 'dot1x <parameters>', 'mono'),
          ('Format', 'ip <parameters>', 'mono'),
          ('Mode', 'Privileged EXEC', 'sans')]),
])
