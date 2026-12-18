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
      [_('Version'), metadata.TECHDISK_VERSION || _('Unknown')],
      [_('Edition'), metadata.TECHDISK_EDITION || _('Home LTE Edition')],
      [_('OpenWrt'), (board.release && board.release.description) || _('Unknown')],
      [_('Kernel'), board.kernel || _('Unknown')],
      [_('Hardware'), board.model || _('Unknown')],
      [_('Board'), board.board_name || _('Unknown')]
    ];
    var details = E('dl', { 'class': 'td-details' });
    rows.forEach(function(row) {
      details.appendChild(E('dt', {}, row[0]));
      details.appendChild(E('dd', {}, row[1]));
    });
    return E('div', { 'class': 'techdisk-about' }, [
      E('div', { 'class': 'cbi-section td-device-card' }, [
        E('div', { 'class': 'td-heading' }, [
          E('img', { 'src': '/luci-static/techdisk/ceylonwrt-icon.png', 'alt': '' }),
          E('div', {}, [
            E('h2', {}, 'CeylonWRT'),
            E('p', {}, _('Home LTE Edition'))
          ])
        ]),
        details
      ]),
      E('div', { 'class': 'cbi-section' }, [
        E('h3', {}, _('Project and acknowledgements')),
        E('p', {}, E('a', { 'href': 'https://github.com/MadhukaH/CeylonWRT' }, 'CeylonWRT repository')),
        E('p', {}, [_('Developed by '), E('a', { 'href': 'https://github.com/MadhukaH' }, 'MadhukaH')]),
        E('p', {}, E('a', { 'href': 'tel:0704006690' }, '070 400 6690')),
        E('p', {}, _('Built on OpenWrt and LuCI. The Argon theme and other components retain their respective licenses.'))
      ])
    ]);
  },

  handleSaveApply: null,
  handleSave: null,
  handleReset: null
});
