'use strict';
'require view';
'require rpc';
'require fs';

var getBoard = rpc.declare({
  object: 'system',
  method: 'board'
});

return view.extend({
  load: function() {
    return Promise.all([
      L.resolveDefault(getBoard(), {}),
      L.resolveDefault(fs.read('/etc/techdisk-release'), '')
    ]);
  },

  render: function(data) {
    var board = data[0] || {};
    var metadata = {};
    String(data[1] || '').split('\n').forEach(function(line) {
      var match = line.match(/^(TECHDISK_[A-Z_]+)="([^"]*)"$/);
      if (match) metadata[match[1]] = match[2];
    });
    var rows = [
      [_('OpenWrt'), (board.release && board.release.description) || _('Unknown')],
      [_('Kernel'), board.kernel || _('Unknown')],
      [_('Hardware'), board.model || _('Unknown')],
      [_('Board'), board.board_name || _('Unknown')]
    ];
    var details = E('dl', { 'class': 'td-details' });
    rows.forEach(function(row) {
      details.appendChild(E('div', { 'class': 'td-detail' }, [
        E('dt', {}, row[0]),
        E('dd', {}, row[1])
      ]));
    });
    return E('div', { 'class': 'techdisk-about' }, [
      E('section', { 'class': 'td-device-card', 'aria-label': _('Device information') }, [
        E('div', { 'class': 'td-heading' }, [
          E('img', { 'src': '/luci-static/techdisk/ceylonwrt-icon.png', 'alt': '' }),
          E('div', { 'class': 'td-heading-text' }, [
            E('h2', {}, 'CeylonWRT'),
            E('p', {}, metadata.TECHDISK_EDITION || _('Home LTE Edition'))
          ]),
          E('span', { 'class': 'td-version' }, [
            E('span', {}, _('Version')), ' ', metadata.TECHDISK_VERSION || _('Unknown')
          ])
        ]),
        E('h3', { 'class': 'td-section-title' }, _('Device information')),
        details
      ]),
      E('section', { 'class': 'td-project-card', 'aria-label': _('Project and acknowledgements') }, [
        E('h3', { 'class': 'td-section-title' }, _('Project and acknowledgements')),
        E('div', { 'class': 'td-project-links' }, [
          E('a', { 'href': 'https://github.com/MadhukaH/CeylonWRT' }, _('CeylonWRT repository')),
          E('a', { 'href': 'https://github.com/MadhukaH' }, _('Developer · MadhukaH')),
          E('a', { 'href': 'tel:0704006690' }, '070 400 6690')
        ]),
        E('p', { 'class': 'td-credits' }, _('Built on OpenWrt and LuCI. The Argon theme and other components retain their respective licenses.'))
      ])
    ]);
  },

  handleSaveApply: null,
  handleSave: null,
  handleReset: null
});
