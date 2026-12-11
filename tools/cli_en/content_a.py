# -*- coding: utf-8 -*-
"""Front matter: title page note + the unnumbered "Using the Command-Line
Interface" chapter (source: 命令约定 / 命令模式转换, page 1)."""
from model import sec, h2, p, bul, note, table, code

COVER = [
    ('Software User Manual', 12.0),
    ('RTL9301', 22.5),
    ('BAR', 2.0),
    ('CLI Command Reference', 20.0),
    ('ICOS CLI Command Reference', 14.0),
    ('SOFTWARE VERSION 3.3.2', 14.0),
    ('Revision A', 12.0),
]

# ---------------------------------------------------------------- diagram
_MODES = [
    ('interface 0/1', '(Interface 0/1)', 'physical interface'),
    ('interface vlan 10', '(Interface vlan 10)', 'SVI'),
    ('interface lag 1', '(Interface lag 1)', 'link aggregation'),
    ('interface loopback 0', '', 'loopback interface'),
    ('vlan 1', '(Config)(Vlan 1)', 'VLAN Config'),
    ('line console|telnet|ssh', '(Config-line)', 'Line Config'),
    ('router ospf|rip|bgp', '(Config-router)', 'Router Config'),
]
_W = 26


def _diagram():
    out = ['(>) User EXEC',
           '   \u2502 enable',
           '   \u25bc',
           '(#) Privileged EXEC',
           '   \u2502 configure',
           '   \u25bc',
           '(Config) Global Config']
    for i, (cmd, prompt, what) in enumerate(_MODES):
        branch = '\u2514\u2500' if i == len(_MODES) - 1 else '\u251c\u2500'
        pad = '\u2500' * max(1, _W - len(cmd) - 1)
        rhs = ('%s %s' % (prompt, what)).strip() if prompt else what
        out.append('   %s %s %s> %s' % (branch, cmd, pad, rhs))
    return out


DIAGRAM = _diagram()

FRONT = sec('', 'Using the Command-Line Interface',
            'Using the Command-Line Interface', [
    p('This manual documents the command-line interface (CLI) of the RTL9301 '
      'switch and is based on ICOS CLI Command Reference 3.3.2, Revision A. '
      'For the differences from the previous release, ICOS CLI Command '
      'Reference 3.3.1, see Section 10.'),
    p('This chapter describes the CLI conventions and the transitions between '
      'command modes. It contains the following sections:'),
    bul(['Command Conventions',
         'Prompt and Mode Identifiers',
         'Parameter Conventions',
         'Using the No Form of a Command',
         'Command Mode Transitions']),

    h2('Command Conventions'),
    p('The following conventions apply throughout this manual.'),
    bul(['**The prompt identifies the mode.** The prompt tells you which view '
         'you are in: `(NoID) >` for User EXEC, `(NoID) #` for Privileged '
         'EXEC, `(NoID) (Config)#` for Global Config, '
         '`(NoID) (Interface 0/1)#` for Interface Config, '
         '`(NoID) (Config)(Vlan 1)#` for VLAN Config, `(NoID) (Config-line)#` '
         'for Line Config, and `(NoID) (Config-router)#` for Router Config. '
         'Table 1 lists the prompts.',
         '**The no form.** Most configuration commands accept the `no` prefix '
         'to undo the command. The help output does not normally list the `no` '
         'form separately, so this manual does not repeat it for every '
         'command.',
         '**Parameter notation.** `<parameter>` is a required placeholder, '
         '`[parameter]` is optional, and `{a | b}` means that you must select '
         'one of the alternatives. Table 2 describes the conventions.']),

    h2('Prompt and Mode Identifiers'),
    p('Every prompt ends with the character that identifies the privilege '
      'level of the view: `>` for User EXEC and `#` for all configuration and '
      'Privileged EXEC views. `(NoID)` is the placeholder the CLI prints when '
      'no hostname is configured; after you set a hostname the hostname '
      'replaces it.'),
    table('Prompts and Command Modes',
          ['Prompt', 'Command mode'],
          [['(NoID) >', 'User EXEC'],
           ['(NoID) #', 'Privileged EXEC'],
           ['(NoID) (Config)#', 'Global Config'],
           ['(NoID) (Interface 0/1)#', 'Interface Config'],
           ['(NoID) (Config)(Vlan 1)#', 'VLAN Config'],
           ['(NoID) (Config-line)#', 'Line Config'],
           ['(NoID) (Config-router)#', 'Router Config']],
          [0.42, 0.58], ['mono', 'sans']),

    h2('Parameter Conventions'),
    p('The parameters for a command might include mandatory values, optional '
      'values, or keyword choices. Parameters are order-dependent. Table 2 '
      'describes the conventions this document uses to distinguish between '
      'value types.'),
    table('Parameter Conventions',
          ['Symbol', 'Example', 'Description'],
          [['< > angle brackets', '<value>',
            'Indicates a required parameter. You must replace the italicized '
            'text and the brackets with an appropriate value.'],
           ['[ ] square brackets', '[value]',
            'Indicates an optional parameter, so you are not required to '
            'enter a value in place of the parameter.'],
           ['{ } curly braces', '{a | b}',
            'Indicates that you must select one parameter from the list of '
            'choices.'],
           ['| vertical bar', 'a | b',
            'Separates the mutually exclusive choices inside a { } list.']],
          [0.24, 0.20, 0.56], ['sans', 'mono', 'sans']),

    h2('Using the No Form of a Command'),
    p('The `no` keyword is a specific form of an existing command and does not '
      'represent a new or distinct command. Most configuration commands have a '
      '`no` form, which you use to reverse the action of a command or to reset '
      'a value back to the default.'),
    note('The help output does not normally list the `no` form separately. '
         'This manual therefore does not repeat the `no` form for every '
         'command.'),

    h2('Command Mode Transitions'),
    p('The following diagram shows how to move between the command modes and '
      'the prompt that each mode displays.'),
    code(DIAGRAM),
    p('Use `exit` to leave the current mode one level at a time. Use `logout` '
      'or `quit` to end the session immediately.'),
])
