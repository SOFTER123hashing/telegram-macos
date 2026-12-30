from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re, struct, sys, zlib, subprocess

here = Path(__file__).resolve().parent
td = Path(sys.argv[1]).resolve() / 'Telegram'
for path, revision in [(td.parent,'9c7a5c6e2981217889822d18931b10a25316fadd'),(td/'lib_ui','c027ba17b23ee1a6afcaca11cad61878beab6b3c')]:
    if subprocess.check_output(['git','rev-parse','HEAD'],cwd=path,text=True).strip()!=revision:
        raise ValueError(path)
swift = (here.parent/'packages/ColorPalette/Sources/ColorPalette/ColorPalette.swift').read_text('utf8')
base = td/'lib_ui/ui/colors.palette'
original = base.read_text('utf8')
keys = set(re.findall(r'^(\w+):',original,re.M))
def png(color):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    row = b'\0'+bytes.fromhex(color[1:])*128
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',128,128,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(row*128))+chunk(b'IEND',b'')

def theme(name, source, resource):
    part = swift.split('public let '+source+' =',1)[1].split('public let ',1)[0]
    c = {k:'#'+v for k,v in re.findall(r'^\s*(\w+):\s*\[?NSColor\(0x([a-fA-F0-9]{6})\b',part,re.M)}
    colors={}
    def setcolor(key,targets):
        for target in targets.split():
            if target not in keys:
                raise ValueError(target)
            colors[target]=c[key]
    setcolor('background','windowBg dialogsBg historyComposeAreaBg topBarBg menuBg')
    setcolor('text','windowFg windowBoldFg windowBoldFgOver dialogsNameFg')
    setcolor('grayText','windowSubTextFg dialogsDateFg dialogsTextFg')
    setcolor('grayBackground','windowBgOver dialogsBgOver filterInputInactiveBg menuBgOver')
    setcolor('accent','windowBgActive windowActiveTextFg dialogsUnreadBg activeButtonBg filterInputBorderFg dialogsSentIconFg dialogsTextFgService')
    setcolor('accentSelect','dialogsBgActive activeButtonBgOver')
    setcolor('bubbleBackground_incoming','msgInBg')
    setcolor('bubbleBackground_outgoing','msgOutBg')
    setcolor('selectTextBubble_outgoing','msgOutBgSelected')
    setcolor('textBubble_incoming','historyTextInFg')
    setcolor('linkBubble_incoming','historyLinkInFg')
    setcolor('grayTextBubble_incoming','msgInDateFg')
    setcolor('textBubble_outgoing','historyTextOutFg historyLinkOutFg historyFileNameOutFg msgOutServiceFg msgOutReplyBarColor msgOutMonoFg msgFileThumbLinkOutFg msgWaveformOutActive')
    setcolor('grayTextBubble_outgoing','msgOutDateFg historyOutIconFg historySendingOutIconFg')
    for key in list(colors):
        if key+'Selected' in keys and key+'Selected' not in colors and 'Out' in key:
            colors[key+'Selected']=colors[key]
    path=td/'Resources'/resource
    with ZipFile(path) as archive:
        palette=archive.read('colors.tdesktop-theme').decode('utf-8-sig')
    for key,value in colors.items():
        line=f'{key}: {value};'
        palette,n=re.subn(r'^'+key+r'\s*:[^;]+;',line,palette,flags=re.M)
        if not n:
            palette+='\n'+line
    file=here/(name+'.tdesktop-theme')
    with ZipFile(file,'w',ZIP_DEFLATED) as out:
        out.writestr('colors.tdesktop-theme',palette)
        out.writestr('background.png',png(c['chatBackground']))
    path.write_bytes(file.read_bytes())
    print(name,len(colors))
    return colors

day=theme('Mac-Day','whitePalette','day-blue.tdesktop-theme')
theme('Mac-Night','nightAccentPalette','night.tdesktop-theme')
base.write_text(re.sub(r'^(\w+):[^;]+;',lambda m:m[1]+': '+day[m[1]]+';' if m[1] in day else m[0],original,flags=re.M),'utf8')

def edit(file, changes):
    path=td/file
    s=path.read_text('utf8')
    for a,b in changes.items():
        if s.count(a)!=1:
            raise ValueError((file,a,s.count(a)))
        s=s.replace(a,b)
    path.write_text(s,'utf8')

edit('SourceFiles/dialogs/dialogs.style',{
    'dialogsDateFont: font(13px);':'dialogsDateFont: font(12px);',
    'dialogsUnreadHeight: 19px;':'dialogsUnreadHeight: 20px;',
    'dialogsRowHeight: 62px;':'dialogsRowHeight: 70px;',
    'dialogsFilterPadding: point(7px, 7px);':'dialogsFilterPadding: point(10px, 9px);',
    'padding: margins(10px, 8px, 10px, 8px);\n\tphotoSize: 46px;\n\tnameLeft: 68px;\n\tnameTop: 10px;\n\ttextLeft: 68px;\n\ttextTop: 34px;':
    'padding: margins(10px, 8px, 10px, 8px);\n\tphotoSize: 54px;\n\tnameLeft: 74px;\n\tnameTop: 13px;\n\ttextLeft: 74px;\n\ttextTop: 37px;',
    'height: 72px;\n\ttextTop: 30px;':'height: 76px;\n\ttextTop: 32px;'})
edit('SourceFiles/ui/chat/chat.style',{'msgMaxWidth: 430px;':'msgMaxWidth: 480px;','msgPadding: margins(11px, 8px, 11px, 8px);':'msgPadding: margins(12px, 7px, 12px, 7px);','bubbleRadiusLarge: 16px;':'bubbleRadiusLarge: 18px;'})
edit('SourceFiles/info/info.style',{'topBarHeight: 54px;':'topBarHeight: 50px;'})
edit('lib_ui/ui/layers/layers.style',{'boxRadius: 8px;':'boxRadius: 14px;'})
edit('lib_ui/ui/widgets/widgets.style',{'buttonRadius: 4px;':'buttonRadius: 9px;'})

edit('SourceFiles/dialogs/dialogs.style',{
    'dialogsRowHeight: 70px;':'''dialogsRowHeight: 70px;
macTabInset: 4px;
macTabHeight: 48px;
macTabBottom: 64px;
macTabMargins: 40px;
macTabMaxWidth: 500px;
macTabMinWidth: 208px;'''})
edit('SourceFiles/dialogs/dialogs_widget.h',{
    'object_ptr<Ui::RpWidget> _searchControls;':'QWidget *_macTabs = nullptr;\n\tobject_ptr<Ui::RpWidget> _searchControls;'})
edit('SourceFiles/dialogs/dialogs_widget.cpp',{
    'namespace Dialogs {\nnamespace {':(here/'tabs.inc').read_text('utf8'),
    '\tsetupMainMenuToggle();':'''	setupMainMenuToggle();
	if (_layout == Layout::Main) {
		const auto tabs = new MacTabBar(this);
		_macTabs = tabs;
		tabs->addTab(st::menuIconUserShow, tr::lng_menu_contacts(tr::now), false, [=] {
			controller->show(PrepareContactsBox(controller));
		});
		tabs->addTab(st::menuIconPhone, tr::lng_menu_calls(tr::now), false, [=] {
			::Calls::ShowCallsBox(controller);
		});
		tabs->addTab(st::menuIconChats, tr::lng_filters_all(tr::now), true, [this] {
			cancelSearch({});
			scrollToDefault(true);
		});
		tabs->addTab(st::menuIconSettings, tr::lng_menu_settings(tr::now), false, [=] {
			controller->showSettings();
		});
	}''',
    'auto bottomSkip = 0;':'''auto bottomSkip = 0;
	if (_macTabs) {
		const auto w = std::min(int(st::macTabMaxWidth), width() - st::macTabMargins);
		const auto visible = w >= st::macTabMinWidth && height() > 3 * st::macTabBottom;
		_macTabs->setVisible(visible);
		if (visible) {
			bottomSkip = st::macTabBottom;
			_macTabs->setGeometry((width() - w) / 2, height() - bottomSkip, w, st::macTabHeight);
		}
	}'''})
