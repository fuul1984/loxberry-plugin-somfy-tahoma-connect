package somfy_ui;
use strict;
use warnings;
use Exporter 'import';
our @EXPORT_OK = qw(css nav esc category icon protocol empty_state);

sub esc {
    my $text = shift // '';
    $text =~ s/&/&amp;/g;
    $text =~ s/</&lt;/g;
    $text =~ s/>/&gt;/g;
    $text =~ s/"/&quot;/g;
    return $text;
}

sub protocol {
    my $id = shift // '';
    return 'io'  if $id =~ m{^io://}i;
    return 'RTS' if $id =~ m{^rts://}i;
    return 'intern/sonstig';
}

sub category {
    my $device = shift;
    my $text = lc join(' ', map { $_ // '' } ($device->{label}, $device->{widget}, $device->{type}));
    return 'Sensor'          if $text =~ /(sensor|sunis|eolis|thermis|luminance|temperature|wind|rain)/;
    return 'Terrassendach'   if $text =~ /(pergola|terrassendach|awningvalance)/;
    return 'Markise'         if $text =~ /(awning|markise|sonnenstoren)/;
    return 'Raffstore'       if $text =~ /(venetian|raffstore|exteriorblind)/;
    return 'Rollladen'       if $text =~ /(rollershutter|rollladen|shutter)/;
    return 'Fenster'         if $text =~ /(window|fenster)/;
    return 'Gateway'         if $text =~ /(gateway|kizbox|tahoma|box)/;
    return 'Beleuchtung'     if $text =~ /(light|lighting|lamp)/;
    return 'Sonstiges';
}

sub icon {
    my $category = shift // '';
    return '[SENSOR]'    if $category eq 'Sensor';
    return '[RAFFSTORE]' if $category eq 'Raffstore';
    return '[ROLLLADEN]' if $category eq 'Rollladen';
    return '[MARKISE]'   if $category eq 'Markise';
    return '[DACH]'      if $category eq 'Terrassendach';
    return '[FENSTER]'   if $category eq 'Fenster';
    return '[GATEWAY]'   if $category eq 'Gateway';
    return '[LICHT]'     if $category eq 'Beleuchtung';
    return '[GERAET]';
}

sub nav {
    return q{<nav class="somfy-nav" aria-label="Plugin-Navigation">
<a href="index.cgi">Dashboard</a><a href="settings.cgi">Einstellungen</a><a href="udp_config.cgi">UDP-Konfiguration</a><a href="control.cgi">Steuerung</a><a href="backup.cgi">Backup</a><a href="loxone_export.cgi">Loxone-Export</a><a href="sync.cgi">Werte lesen</a>
</nav><script>(function(){var p=location.pathname.split('/').pop()||'index.cgi';document.querySelectorAll('.somfy-nav a').forEach(function(a){if(a.getAttribute('href')===p)a.classList.add('active')})})();</script>};
}

sub empty_state {
    my ($title,$text,$href,$label)=@_;
    return '<div class="empty-state"><h3>'.esc($title).'</h3><p>'.esc($text).'</p>'.($href?'<a class="somfy-btn somfy-btn-green" href="'.esc($href).'">'.esc($label||'Weiter').'</a>':'').'</div>';
}

sub css {
return q{<style>
:root{--somfy-blue:#075aa7;--somfy-blue-dark:#06467f;--somfy-green:#217a36;--somfy-red:#b3261e;--somfy-grey:#455a64;--somfy-text:#24323a;--somfy-muted:#60717b;--somfy-border:#dce3e7;--somfy-bg:#f4f7f9}
.somfy-wrap{max-width:1280px;margin:0 auto;padding:10px 4px 28px;color:var(--somfy-text);font-family:Arial,sans-serif}.somfy-wrap *{box-sizing:border-box}.somfy-nav,.somfy-actions{display:flex;flex-wrap:wrap;gap:9px;margin:0 0 18px}.somfy-nav{padding:10px;background:#eef3f6;border:1px solid var(--somfy-border);border-radius:10px;position:sticky;top:0;z-index:10}.somfy-nav a,.somfy-btn,.somfy-wrap button.somfy-btn{display:inline-flex!important;align-items:center!important;justify-content:center!important;width:auto!important;min-height:40px!important;padding:9px 14px!important;border-radius:7px!important;background:var(--somfy-blue)!important;color:#fff!important;-webkit-text-fill-color:#fff!important;text-shadow:none!important;font:700 14px/1.25 Arial,sans-serif!important;text-decoration:none!important;border:1px solid var(--somfy-blue-dark)!important;box-shadow:none!important;cursor:pointer!important;opacity:1!important}.somfy-nav a:hover,.somfy-nav a:focus,.somfy-nav a.active,.somfy-btn:hover,.somfy-btn:focus{background:var(--somfy-blue-dark)!important;color:#fff!important;-webkit-text-fill-color:#fff!important}.somfy-nav a.active{box-shadow:inset 0 -3px 0 #fff!important}.somfy-btn-green{background:var(--somfy-green)!important;border-color:#175b27!important}.somfy-btn-red{background:var(--somfy-red)!important;border-color:#861b16!important}.somfy-btn-grey{background:var(--somfy-grey)!important;border-color:#34434a!important}.somfy-card{background:#fff;border:1px solid var(--somfy-border);border-radius:11px;box-shadow:0 2px 9px rgba(21,42,54,.07);padding:20px;margin-bottom:18px;color:var(--somfy-text)}.somfy-card h1,.somfy-card h2,.somfy-card h3{margin-top:0;color:var(--somfy-text)!important}.somfy-card h2{font-size:22px;border-bottom:1px solid #edf1f3;padding-bottom:10px}.somfy-subtitle{color:var(--somfy-muted);margin-top:-5px}.somfy-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-bottom:18px}.somfy-stat{background:#fff;padding:15px;border:1px solid var(--somfy-border);border-radius:9px;box-shadow:0 1px 5px rgba(21,42,54,.05)}.somfy-stat-label{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--somfy-muted);font-weight:700}.somfy-num{font-size:23px;font-weight:700;margin-top:5px}.ok{color:var(--somfy-green)!important}.warn{color:#a56200!important}.bad{color:var(--somfy-red)!important}.running{color:var(--somfy-blue)!important}.status-badge{display:inline-flex;align-items:center;gap:6px;padding:5px 9px;border-radius:999px;font-weight:700;font-size:12px;background:#eef3f6}.status-badge.ok{background:#e8f5eb}.status-badge.bad{background:#fdeceb}.status-badge.running{background:#e8f2fb}.device-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:14px}.device-card{border:1px solid var(--somfy-border);border-radius:10px;padding:16px;background:#fff;min-width:0}.device-title{font-size:18px;font-weight:700;display:flex;align-items:center;gap:7px}.device-icon{font-size:12px;color:var(--somfy-blue);font-weight:700}.tag{display:inline-block;padding:4px 8px;border-radius:999px;background:#edf3f7;margin:5px 4px 5px 0;font-size:12px;color:#35454e}.rssi{height:10px;background:#e0e5e8;border-radius:5px;overflow:hidden}.rssi span{display:block;height:100%;background:var(--somfy-green)}.mono{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:12px;overflow-wrap:anywhere;word-break:break-word}.somfy-grid{display:grid;grid-template-columns:minmax(190px,260px) minmax(0,1fr);gap:12px 18px;align-items:center}.somfy-grid input,.somfy-grid select,.somfy-grid textarea{width:100%;box-sizing:border-box;padding:10px;border:1px solid #bfcbd2;border-radius:6px;background:#fff;color:var(--somfy-text)}.notice{padding:14px;border-radius:8px;background:#fff8e1;border:1px solid #ffe082;margin-bottom:16px}.notice.ok{background:#eaf7ed;border-color:#abd7b4}.notice.bad{background:#fdeceb;border-color:#e8aaa6}.empty-state{text-align:center;padding:34px 18px;border:2px dashed #cbd6dc;border-radius:10px;background:#f8fafb}.empty-state h3{margin-bottom:7px}.empty-state p{color:var(--somfy-muted);max-width:680px;margin:0 auto 16px}table{width:100%;border-collapse:collapse;display:block;overflow-x:auto}th,td{padding:9px;border-bottom:1px solid #ddd;text-align:left;vertical-align:top}th{background:#f3f6f8;white-space:nowrap}.somfy-footer-note{font-size:12px;color:var(--somfy-muted);text-align:center;margin-top:22px}
@media(max-width:700px){.somfy-grid{grid-template-columns:1fr}.somfy-nav{position:static}.somfy-nav a,.somfy-btn,.somfy-wrap button.somfy-btn{width:100%!important}.device-grid{grid-template-columns:1fr}.somfy-card{padding:15px}}
</style>};
}
1;
