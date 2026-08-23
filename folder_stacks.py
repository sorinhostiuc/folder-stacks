#!/usr/bin/env python3
"""
Folder Stacks - System Tray Launcher
Two-panel design: folder list + file stack side by side.
Features: Grid/List/Details, sorting, dark/light theme, folder colors, drag&drop, RO/EN.
Requires: pip install PySide6
"""

import sys, os, json, subprocess
from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFileDialog, QSystemTrayIcon, QMenu,
    QScrollArea, QGridLayout, QFrame, QToolButton,
    QButtonGroup, QColorDialog, QGraphicsOpacityEffect
)
from PySide6.QtCore import (
    Qt, QPoint, QSize, QTimer, QRect, QUrl, QMimeData,
    QPropertyAnimation, QEasingCurve
)
from PySide6.QtGui import (
    QIcon, QPixmap, QPainter, QColor, QFont, QCursor,
    QAction, QPainterPath, QPen, QDrag
)

CONFIG_FILE = Path.home() / ".folder_stacks.json"

# =============================================
#  I18N
# =============================================
STRINGS = {
    "ro": {
        "app_title":"Folder Stacks","add_folder":"Adauga folder","choose_folder":"Alege un folder",
        "remove":"Elimina","close":"Inchide","theme":"Tema","language":"Limba",
        "start_with_windows":"Porneste cu Windows","open_in_explorer":"Deschide in Explorer",
        "no_folders":"Niciun folder adaugat.\nClick + pentru a adauga.",
        "folder_color":"Culoare folder","custom_color":"Culoare custom...","choose_color":"Alege culoare",
        "sort_name":"Nume","sort_modified":"Ultima modificare","sort_created":"Data creare",
        "sort_size":"Dimensiune","sort_asc":"Ascendent (A\u2192Z)","sort_desc":"Descendent (Z\u2192A)",
        "col_name":"Nume","col_size":"Dim.","col_modified":"Modificat",
        "sl_name":"Nume","sl_modified":"Modificat","sl_created":"Creat","sl_size":"Dim.",
        "yesterday":"Ieri","days_ago":"Acum {n} zile",
        "color_blue":"Albastru","color_red":"Rosu","color_green":"Verde","color_orange":"Portocaliu",
        "color_purple":"Mov","color_yellow":"Galben","color_cyan":"Cyan","color_pink":"Roz","color_gray":"Gri",
    },
    "en": {
        "app_title":"Folder Stacks","add_folder":"Add folder","choose_folder":"Choose a folder",
        "remove":"Remove","close":"Close","theme":"Theme","language":"Language",
        "start_with_windows":"Start with Windows","open_in_explorer":"Open in Explorer",
        "no_folders":"No folders added.\nClick + to add one.",
        "folder_color":"Folder color","custom_color":"Custom color...","choose_color":"Choose color",
        "sort_name":"Name","sort_modified":"Last modified","sort_created":"Date created",
        "sort_size":"Size","sort_asc":"Ascending (A\u2192Z)","sort_desc":"Descending (Z\u2192A)",
        "col_name":"Name","col_size":"Size","col_modified":"Modified",
        "sl_name":"Name","sl_modified":"Modified","sl_created":"Created","sl_size":"Size",
        "yesterday":"Yesterday","days_ago":"{n} days ago",
        "color_blue":"Blue","color_red":"Red","color_green":"Green","color_orange":"Orange",
        "color_purple":"Purple","color_yellow":"Yellow","color_cyan":"Cyan","color_pink":"Pink","color_gray":"Gray",
    },
}
_current_lang = "ro"
def set_lang(l): global _current_lang; _current_lang = l if l in STRINGS else "ro"
def L(k): return STRINGS.get(_current_lang, STRINGS["ro"]).get(k, k)

FOLDER_COLORS_KEYS = [
    ("color_blue","#4A90D9"),("color_red","#D94A4A"),("color_green","#4AD97A"),
    ("color_orange","#D9944A"),("color_purple","#9A4AD9"),("color_yellow","#D9C84A"),
    ("color_cyan","#4AD9D9"),("color_pink","#D94A90"),("color_gray","#8E8E93"),
]
DEFAULT_FOLDER_COLOR = "#4A90D9"

# =============================================
#  THEME
# =============================================
THEMES = {
    "dark": {
        "bg":"rgba(28,28,28,240)","bg_hover":"rgba(255,255,255,0.08)","border":"rgba(255,255,255,0.1)",
        "text":"rgba(255,255,255,0.9)","text_dim":"rgba(255,255,255,0.55)","text_muted":"rgba(255,255,255,0.35)",
        "text_faint":"rgba(255,255,255,0.25)","accent":"rgba(90,160,235,0.9)","accent_bg":"rgba(90,160,235,0.2)",
        "danger_bg":"rgba(255,80,80,0.3)","danger_text":"rgba(255,100,100,0.9)",
        "separator":"rgba(255,255,255,0.08)","scrollbar":"rgba(255,255,255,0.2)",
        "tooltip_bg":"rgba(30,30,30,230)","tooltip_text":"white",
        "btn_text":"rgba(255,255,255,0.45)","btn_hover":"rgba(255,255,255,0.7)",
        "checked_bg":"rgba(90,160,235,0.2)","checked_text":"rgba(90,160,235,0.95)",
        "mi_on":"rgba(90,160,235,0.9)","mi_off":"rgba(255,255,255,0.1)",
        "mb_on":"rgba(90,160,235,1)","mb_off":"rgba(255,255,255,0.2)",
    },
    "light": {
        "bg":"rgba(245,245,247,245)","bg_hover":"rgba(0,0,0,0.06)","border":"rgba(0,0,0,0.1)",
        "text":"rgba(0,0,0,0.88)","text_dim":"rgba(0,0,0,0.55)","text_muted":"rgba(0,0,0,0.38)",
        "text_faint":"rgba(0,0,0,0.22)","accent":"rgba(0,122,255,0.9)","accent_bg":"rgba(0,122,255,0.1)",
        "danger_bg":"rgba(255,59,48,0.15)","danger_text":"rgba(255,59,48,0.9)",
        "separator":"rgba(0,0,0,0.07)","scrollbar":"rgba(0,0,0,0.15)",
        "tooltip_bg":"rgba(255,255,255,240)","tooltip_text":"black",
        "btn_text":"rgba(0,0,0,0.4)","btn_hover":"rgba(0,0,0,0.7)",
        "checked_bg":"rgba(0,122,255,0.15)","checked_text":"rgba(0,122,255,0.95)",
        "mi_on":"rgba(0,122,255,0.9)","mi_off":"rgba(0,0,0,0.1)",
        "mb_on":"rgba(0,122,255,1)","mb_off":"rgba(0,0,0,0.15)",
    },
}
_ct = THEMES["dark"]
def T(k): return _ct.get(k,"")
def set_theme(n): global _ct; _ct = THEMES.get(n, THEMES["dark"])

def btt(): return f"QToolTip{{background-color:{T('tooltip_bg')};color:{T('tooltip_text')};border:1px solid {T('border')};border-radius:6px;padding:4px 8px;font-size:11px;}}"
def bms():
    return f"""QMenu{{background:{T('bg')};color:{T('text')};border:1px solid {T('border')};border-radius:10px;padding:6px;}}
        QMenu::item{{padding:7px 24px;border-radius:6px;font-size:12px;}}QMenu::item:selected{{background:{T('bg_hover')};}}
        QMenu::separator{{height:1px;background:{T('separator')};margin:4px 12px;}}
        QMenu::indicator{{width:14px;height:14px;margin-left:6px;}}
        QMenu::indicator:checked{{image:none;background:{T('mi_on')};border-radius:3px;border:1px solid {T('mb_on')};}}
        QMenu::indicator:unchecked{{image:none;background:{T('mi_off')};border-radius:3px;border:1px solid {T('mb_off')};}}"""
def btg():
    return f"""QToolButton{{background:transparent;color:{T('btn_text')};border:none;border-radius:5px;padding:4px 8px;font-size:11px;font-weight:bold;}}
        QToolButton:hover{{background:{T('bg_hover')};color:{T('btn_hover')};}}QToolButton:checked{{background:{T('checked_bg')};color:{T('checked_text')};}}"""
def bsb():
    return f"""QPushButton{{background:transparent;color:{T('text_muted')};border:none;border-radius:5px;padding:4px 8px;font-size:10px;}}
        QPushButton:hover{{background:{T('bg_hover')};color:{T('btn_hover')};}}QPushButton::menu-indicator{{width:0;height:0;}}"""
def scroll_css():
    return f"""QScrollArea{{background:transparent;border:none;}}QScrollArea>QWidget>QWidget{{background:transparent;}}
        QScrollBar:vertical{{background:transparent;width:5px;}}QScrollBar::handle:vertical{{background:{T('scrollbar')};border-radius:2px;min-height:20px;}}
        QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{{height:0;}}"""

# =============================================
#  UTILITY
# =============================================
def gfi(fp, sz=48):
    from PySide6.QtWidgets import QFileIconProvider
    from PySide6.QtCore import QFileInfo
    return QFileIconProvider().icon(QFileInfo(str(fp)))

def op(fp):
    fp=str(fp)
    if sys.platform=="win32": os.startfile(fp)
    elif sys.platform=="darwin": subprocess.Popen(["open",fp])
    else: subprocess.Popen(["xdg-open",fp])

def hsz(n):
    for u in ("B","KB","MB","GB","TB"):
        if abs(n)<1024: return f"{n:.0f} {u}" if u=="B" else f"{n:.1f} {u}"
        n/=1024
    return f"{n:.1f} PB"

def hdt(ts):
    dt=datetime.fromtimestamp(ts);d=datetime.now()-dt
    if d.days==0: return dt.strftime("%H:%M")
    elif d.days==1: return L("yesterday")+" "+dt.strftime("%H:%M")
    elif d.days<7: return L("days_ago").format(n=d.days)
    else: return dt.strftime("%d.%m.%Y")

def mktray():
    s=64;px=QPixmap(s,s);px.fill(Qt.transparent);p=QPainter(px);p.setRenderHint(QPainter.Antialiasing)
    for i,c in enumerate(["#3A7BD5","#4A90D9","#5BA0E9"]):
        yo=(2-i)*8+8;pa=QPainterPath();pa.addRoundedRect(6,yo,s-12,22,5,5)
        p.setBrush(QColor(c));p.setPen(QPen(QColor(c).darker(120),1));p.drawPath(pa)
        if i==2:
            t=QPainterPath();t.addRoundedRect(8,yo-6,18,8,3,3)
            p.setBrush(QColor(c).lighter(110));p.setPen(QPen(QColor(c).darker(110),0.5));p.drawPath(t)
    p.end();return QIcon(px)

def mkfld(color="#4A90D9",size=48):
    px=QPixmap(size,size);px.fill(Qt.transparent);p=QPainter(px);p.setRenderHint(QPainter.Antialiasing)
    b=QPainterPath();b.addRoundedRect(2,size*0.28,size-4,size*0.62,5,5)
    p.setBrush(QColor(color));p.setPen(QPen(QColor(color).darker(120),1.2));p.drawPath(b)
    t=QPainterPath();t.addRoundedRect(4,size*0.17,size*0.42,size*0.17,3,3)
    p.setBrush(QColor(color).lighter(110));p.setPen(QPen(QColor(color).darker(110),0.8));p.drawPath(t)
    p.end();return QIcon(px)

def sort_items(items,sk,sd):
    rev=(sd=="desc")
    if sk=="name": items.sort(key=lambda p:(not p.is_dir(),p.name.lower()),reverse=rev)
    elif sk=="modified": items.sort(key=lambda p:(not p.is_dir(),p.stat().st_mtime),reverse=not rev)
    elif sk=="created": items.sort(key=lambda p:(not p.is_dir(),p.stat().st_ctime),reverse=not rev)
    elif sk=="size":
        def gs(p):
            try:return p.stat().st_size if p.is_file() else 0
            except:return 0
        items.sort(key=lambda p:(not p.is_dir(),gs(p)),reverse=not rev)
    return items

# =============================================
#  DRAGGABLE WIDGETS
# =============================================
class DragBtn(QPushButton):
    def __init__(s,fp,parent=None):super().__init__(parent);s.fp=fp;s._ds=None
    def mousePressEvent(s,e):
        if e.button()==Qt.LeftButton:s._ds=e.position().toPoint()
        super().mousePressEvent(e)
    def mouseMoveEvent(s,e):
        if s._ds and(e.position().toPoint()-s._ds).manhattanLength()>=10:
            d=QDrag(s);m=QMimeData();m.setUrls([QUrl.fromLocalFile(str(s.fp))]);d.setMimeData(m)
            d.setPixmap(gfi(s.fp,32).pixmap(32,32));d.setHotSpot(QPoint(16,16));d.exec(Qt.CopyAction|Qt.MoveAction);s._ds=None
    def mouseReleaseEvent(s,e):s._ds=None;super().mouseReleaseEvent(e)

class DragRow(QWidget):
    def __init__(s,fp,on_click,parent=None):super().__init__(parent);s.fp=fp;s.oc=on_click;s._ds=None
    def mousePressEvent(s,e):
        if e.button()==Qt.LeftButton:s._ds=e.position().toPoint()
    def mouseMoveEvent(s,e):
        if s._ds and(e.position().toPoint()-s._ds).manhattanLength()>=10:
            d=QDrag(s);m=QMimeData();m.setUrls([QUrl.fromLocalFile(str(s.fp))]);d.setMimeData(m)
            d.setPixmap(gfi(s.fp,32).pixmap(32,32));d.setHotSpot(QPoint(16,16));d.exec(Qt.CopyAction|Qt.MoveAction);s._ds=None
    def mouseReleaseEvent(s,e):
        if s._ds and e.button()==Qt.LeftButton:s.oc()
        s._ds=None


# =============================================
#  FILE STACK POPUP (appears next to folder panel)
# =============================================
class FileStackPopup(QWidget):
    """File list popup that positions itself next to the folder panel."""
    def __init__(self, folder_path, app_ref, anchor_rect, parent=None):
        super().__init__(parent, Qt.Popup | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
        self.fp = Path(folder_path)
        self.app_ref = app_ref
        self.anchor_rect = anchor_rect
        self._build_ui()
        self._position()
        self._fade_in()

    def _get_items(self):
        try: items = [i for i in self.fp.iterdir() if not i.name.startswith(".")]
        except PermissionError: items = []
        return sort_items(items, self.app_ref.sort_key, self.app_ref.sort_dir)

    def _build_ui(self):
        layout = QVBoxLayout(self); layout.setContentsMargins(4,4,4,4)
        container = QWidget(); container.setObjectName("fsp")
        container.setStyleSheet(f"#fsp{{background-color:{T('bg')};border-radius:12px;border:1px solid {T('border')};}}")
        cl = QVBoxLayout(container); cl.setContentsMargins(8,8,8,8); cl.setSpacing(4)

        # Toolbar
        tb = QHBoxLayout(); tb.setContentsMargins(4,2,4,2); tb.setSpacing(4)
        tl = QLabel(self.fp.name); tl.setStyleSheet(f"color:{T('text_dim')};font-size:11px;font-weight:bold;")
        tb.addWidget(tl); tb.addStretch()
        vm=self.app_ref.view_mode;sk=self.app_ref.sort_key;sd=self.app_ref.sort_dir
        vg=QButtonGroup(container);vg.setExclusive(True)
        for mode,label in [("grid","\u25a6"),("list","\u2261"),("details","\u2630")]:
            b=QToolButton();b.setText(label);b.setCheckable(True);b.setChecked(mode==vm)
            b.setStyleSheet(btg());b.setFixedSize(28,24);b.setToolTip(mode.capitalize())
            b.clicked.connect(lambda _,m=mode:self._chg_view(m));vg.addButton(b);tb.addWidget(b)
        lm={"name":L("sl_name"),"modified":L("sl_modified"),"created":L("sl_created"),"size":L("sl_size")}
        ar="\u25b2" if sd=="asc" else "\u25bc"
        sb=QPushButton(f"{lm.get(sk,'Name')} {ar}");sb.setStyleSheet(bsb());sb.setFixedHeight(24)
        sm=QMenu(sb);sm.setStyleSheet(bms())
        for k,lk in [("name","sort_name"),("modified","sort_modified"),("created","sort_created"),("size","sort_size")]:
            a=sm.addAction(L(lk));a.setCheckable(True);a.setChecked(k==sk);a.triggered.connect(lambda _,kk=k:self._chg_sort(kk))
        sm.addSeparator()
        aa=sm.addAction(L("sort_asc"));aa.setCheckable(True);aa.setChecked(sd=="asc");aa.triggered.connect(lambda:self._chg_sd("asc"))
        da=sm.addAction(L("sort_desc"));da.setCheckable(True);da.setChecked(sd=="desc");da.triggered.connect(lambda:self._chg_sd("desc"))
        sb.setMenu(sm);tb.addWidget(sb);cl.addLayout(tb)
        sep=QFrame();sep.setFrameShape(QFrame.HLine);sep.setStyleSheet(f"background:{T('separator')};max-height:1px;margin:2px 0;");cl.addWidget(sep)

        # Content
        scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(scroll_css())
        items=self._get_items()
        if vm=="grid": scroll.setWidget(self._grid(items));w,h=4*88+40,min(80+((min(len(items),80)+3)//4)*85,420)
        elif vm=="list": scroll.setWidget(self._list(items));w,h=300,min(80+len(items)*34,420)
        else: scroll.setWidget(self._details(items));w,h=400,min(80+len(items)*30,420)
        cl.addWidget(scroll)

        ob=QPushButton(L("open_in_explorer"));ob.setCursor(Qt.PointingHandCursor)
        ob.setStyleSheet(f"QPushButton{{background:{T('bg_hover')};color:{T('text_dim')};border:none;border-radius:6px;padding:7px;font-size:11px;}}QPushButton:hover{{background:{T('accent_bg')};color:{T('accent')};}}")
        ob.clicked.connect(lambda:(op(self.fp),self.close()));cl.addWidget(ob)
        layout.addWidget(container);self.setFixedSize(w,h+50)

    def _chg_view(self,m):
        self.app_ref.view_mode=m;self.app_ref._save_config()
        self.close();FileStackPopup(str(self.fp),self.app_ref,self.anchor_rect).show()
    def _chg_sort(self,k):
        self.app_ref.sort_key=k;self.app_ref._save_config()
        self.close();FileStackPopup(str(self.fp),self.app_ref,self.anchor_rect).show()
    def _chg_sd(self,d):
        self.app_ref.sort_dir=d;self.app_ref._save_config()
        self.close();FileStackPopup(str(self.fp),self.app_ref,self.anchor_rect).show()

    def _grid(self,items):
        w=QWidget();g=QGridLayout(w);g.setSpacing(4);g.setContentsMargins(2,2,2,2)
        for i,item in enumerate(items[:80]):
            r,c=divmod(i,4);g.addWidget(self._gi(item),r,c)
        return w
    def _gi(self,fp):
        b=DragBtn(fp);b.setFixedSize(78,76);b.setCursor(Qt.PointingHandCursor);b.setToolTip(fp.name)
        b.setIcon(gfi(fp,36));b.setIconSize(QSize(36,36))
        n=fp.name;n=n[:9]+".." if len(n)>11 else n;b.setText(n)
        b.setStyleSheet(f"QPushButton{{background:transparent;color:{T('text')};border:none;border-radius:8px;font-size:9px;padding-top:2px;}}QPushButton:hover{{background:{T('bg_hover')};}}")
        b.clicked.connect(lambda _,p=fp:(op(p),self.close()));return b

    def _list(self,items):
        w=QWidget();ly=QVBoxLayout(w);ly.setContentsMargins(2,2,2,2);ly.setSpacing(1)
        for item in items[:100]:ly.addWidget(self._li(item))
        ly.addStretch();return w
    def _li(self,fp):
        b=DragBtn(fp);b.setCursor(Qt.PointingHandCursor);b.setFixedHeight(30)
        b.setIcon(gfi(fp,20));b.setIconSize(QSize(20,20))
        n=fp.name;n=n[:35]+"..." if len(n)>38 else n;b.setText(n)
        b.setStyleSheet(f"QPushButton{{background:transparent;color:{T('text')};border:none;border-radius:6px;font-size:11px;text-align:left;padding:2px 8px;}}QPushButton:hover{{background:{T('bg_hover')};}}")
        b.clicked.connect(lambda _,p=fp:(op(p),self.close()));return b

    def _details(self,items):
        w=QWidget();ly=QVBoxLayout(w);ly.setContentsMargins(2,2,2,2);ly.setSpacing(0)
        hdr=QWidget();hdr.setFixedHeight(24);hl=QHBoxLayout(hdr);hl.setContentsMargins(8,0,8,0);hl.setSpacing(0)
        hs=f"color:{T('text_muted')};font-size:9px;font-weight:bold;"
        nh=QLabel(L("col_name"));nh.setStyleSheet(hs);nh.setFixedWidth(160);hl.addWidget(nh)
        sh=QLabel(L("col_size"));sh.setStyleSheet(hs);sh.setFixedWidth(65);sh.setAlignment(Qt.AlignRight|Qt.AlignVCenter);hl.addWidget(sh)
        dh=QLabel(L("col_modified"));dh.setStyleSheet(hs);dh.setAlignment(Qt.AlignRight|Qt.AlignVCenter);hl.addWidget(dh,1)
        ly.addWidget(hdr)
        sep=QFrame();sep.setFrameShape(QFrame.HLine);sep.setStyleSheet(f"background:{T('separator')};max-height:1px;");ly.addWidget(sep)
        for item in items[:100]:ly.addWidget(self._di(item))
        ly.addStretch();return w
    def _di(self,fp):
        popup=self;row=DragRow(fp,on_click=lambda:(op(fp),popup.close()))
        row.setFixedHeight(26);row.setCursor(Qt.PointingHandCursor)
        row.setStyleSheet(f"QWidget{{border-radius:4px;}}QWidget:hover{{background:{T('bg_hover')};}}")
        hl=QHBoxLayout(row);hl.setContentsMargins(4,0,8,0);hl.setSpacing(4)
        il=QLabel();il.setPixmap(gfi(fp,16).pixmap(16,16));il.setFixedSize(18,18);hl.addWidget(il)
        n=fp.name;n=n[:20]+"..." if len(n)>23 else n
        nl=QLabel(n);nl.setStyleSheet(f"color:{T('text')};font-size:10px;");nl.setFixedWidth(140);hl.addWidget(nl)
        try:st=hsz(fp.stat().st_size) if fp.is_file() else "-"
        except:st="-"
        sl=QLabel(st);sl.setStyleSheet(f"color:{T('text_muted')};font-size:10px;");sl.setFixedWidth(65);sl.setAlignment(Qt.AlignRight|Qt.AlignVCenter);hl.addWidget(sl)
        try:dt=hdt(fp.stat().st_mtime)
        except:dt="-"
        dl=QLabel(dt);dl.setStyleSheet(f"color:{T('text_faint')};font-size:10px;");dl.setAlignment(Qt.AlignRight|Qt.AlignVCenter);hl.addWidget(dl,1)
        return row

    def _position(self):
        geo=QApplication.primaryScreen().availableGeometry()
        # Position to the left of the folder panel
        x=self.anchor_rect.left()-self.width()-2
        if x<geo.left()+4:  # no room on left, go right
            x=self.anchor_rect.right()+2
        y=self.anchor_rect.bottom()-self.height()
        y=max(geo.top()+4,min(y,geo.bottom()-self.height()-4))
        self.move(x,y)

    def _fade_in(self):
        self._opacity=QGraphicsOpacityEffect(self);self.setGraphicsEffect(self._opacity)
        self._anim=QPropertyAnimation(self._opacity,b"opacity")
        self._anim.setDuration(150);self._anim.setStartValue(0.0);self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.OutCubic);self._anim.start()


# =============================================
#  FOLDER PANEL
# =============================================
class FolderPanel(QWidget):
    def __init__(self, app_ref, parent=None):
        super().__init__(parent, Qt.Popup | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
        self.app_ref = app_ref
        self._file_popup = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self); layout.setContentsMargins(4,4,4,4)
        container = QWidget(); container.setObjectName("fp")
        container.setStyleSheet(f"#fp{{background-color:{T('bg')};border-radius:14px;border:1px solid {T('border')};}}")
        cl = QVBoxLayout(container); cl.setContentsMargins(8,12,8,8); cl.setSpacing(2)

        hdr = QLabel(L("app_title"))
        hdr.setStyleSheet(f"color:{T('text_dim')};font-size:11px;font-weight:bold;padding:0 8px 6px 8px;")
        hdr.setAlignment(Qt.AlignCenter); cl.addWidget(hdr)

        folders = self.app_ref.folders
        if not folders:
            e = QLabel(L("no_folders"))
            e.setStyleSheet(f"color:{T('text_muted')};font-size:11px;padding:20px;")
            e.setAlignment(Qt.AlignCenter); cl.addWidget(e)
        else:
            for fi in folders: cl.addWidget(self._row(fi))

        sep = QFrame(); sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"background:{T('separator')};max-height:1px;margin:6px 8px;"); cl.addWidget(sep)

        ab = QPushButton(f"  +  {L('add_folder')}")
        ab.setCursor(Qt.PointingHandCursor)
        ab.setStyleSheet(f"QPushButton{{background:transparent;color:{T('accent')};border:none;border-radius:6px;padding:8px;font-size:12px;font-weight:bold;}}QPushButton:hover{{background:{T('bg_hover')};}}")
        ab.clicked.connect(lambda: (self.close(), self.app_ref._add_folder())); cl.addWidget(ab)

        layout.addWidget(container)
        # Dynamic height based on content
        h = max(len(folders)*52 + 100, 140)
        self.setFixedSize(280, min(h, 500))

    def _row(self, fi):
        row = QWidget(); row.setCursor(Qt.PointingHandCursor); row.setFixedHeight(46)
        row.setStyleSheet(f"QWidget{{border-radius:8px;}}QWidget:hover{{background:{T('bg_hover')};}}")
        hl = QHBoxLayout(row); hl.setContentsMargins(8,4,8,4); hl.setSpacing(10)
        color = fi.get("color", DEFAULT_FOLDER_COLOR)

        il = QLabel(); il.setPixmap(mkfld(color,32).pixmap(32,32)); il.setFixedSize(36,36); hl.addWidget(il)

        tw = QWidget(); tl = QVBoxLayout(tw); tl.setContentsMargins(0,0,0,0); tl.setSpacing(0)
        nl = QLabel(fi.get("name","")); nl.setStyleSheet(f"color:{T('text')};font-size:12px;font-weight:500;")
        ps = fi["path"]; ps = "..."+ps[-28:] if len(ps)>31 else ps
        pl = QLabel(ps); pl.setStyleSheet(f"color:{T('text_muted')};font-size:9px;")
        tl.addWidget(nl); tl.addWidget(pl); hl.addWidget(tw, 1)

        ar = QLabel("\u203a"); ar.setStyleSheet(f"color:{T('text_faint')};font-size:18px;"); ar.setFixedWidth(16)
        ar.setAlignment(Qt.AlignCenter); hl.addWidget(ar)

        def _mp(event, path=fi["path"], clr=color):
            if event.button()==Qt.LeftButton: self._open_stack(path)
            elif event.button()==Qt.RightButton: self._ctx(event.globalPosition().toPoint(), path, clr)
        row.mousePressEvent = _mp
        return row

    def _ctx(self, pos, fp, cc):
        menu = QMenu(); menu.setStyleSheet(bms())
        cm = menu.addMenu(L("folder_color")); cm.setStyleSheet(bms())
        for key,color in FOLDER_COLORS_KEYS:
            a=cm.addAction(L(key));a.setCheckable(True);a.setChecked(color.lower()==cc.lower())
            a.triggered.connect(lambda _,c=color,p=fp:(self.app_ref._on_folder_color(p,c),self.close()))
        cm.addSeparator()
        cm.addAction(L("custom_color")).triggered.connect(lambda:self._custom_color(fp,cc))
        menu.addSeparator()
        menu.addAction(L("open_in_explorer")).triggered.connect(lambda:(op(fp),self.close()))
        menu.addSeparator()
        menu.addAction(L("remove")).triggered.connect(lambda:(self.close(),self.app_ref._remove_folder(fp)))
        menu.exec(pos)

    def _custom_color(self, fp, cc):
        c = QColorDialog.getColor(QColor(cc), self, L("choose_color"))
        if c.isValid(): self.app_ref._on_folder_color(fp, c.name())
        self.close()

    def _open_stack(self, fp):
        if self._file_popup:
            self._file_popup.close(); self._file_popup = None
        rect = self.geometry()
        self._file_popup = FileStackPopup(fp, self.app_ref, rect)
        self._file_popup.show()

    def show_near_tray(self):
        geo = QApplication.primaryScreen().availableGeometry()
        cursor = QCursor.pos()
        x = cursor.x() - self.width()//2
        x = max(geo.left()+4, min(x, geo.right()-self.width()-4))
        y = geo.bottom() - self.height() - 4
        self.move(x, y)
        # Fade in
        self._oe = QGraphicsOpacityEffect(self); self.setGraphicsEffect(self._oe)
        self._fa = QPropertyAnimation(self._oe, b"opacity")
        self._fa.setDuration(150); self._fa.setStartValue(0.0); self._fa.setEndValue(1.0)
        self._fa.setEasingCurve(QEasingCurve.OutCubic); self._fa.start()
        self.show()


# =============================================
#  TRAY APP
# =============================================
class FolderStacksApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        self.app.setFont(QFont("Segoe UI", 10))

        self.folders=[]; self.view_mode="grid"; self.sort_key="name"
        self.sort_dir="asc"; self.theme="dark"; self.lang="ro"
        self._load_config()
        set_theme(self.theme); set_lang(self.lang)
        self.app.setStyleSheet(btt())

        self.tray = QSystemTrayIcon()
        ico = self._rp("folder_stacks.ico")
        self.tray.setIcon(QIcon(ico) if os.path.exists(ico) else mktray())
        self.tray.setToolTip("Folder Stacks")
        self.tray.activated.connect(self._on_tray)
        self._rebuild_menu()
        self.tray.show()
        self._popup = None; self._file_popup = None

    def _rebuild_menu(self):
        menu = QMenu(); menu.setStyleSheet(bms())
        menu.addAction(L("add_folder")).triggered.connect(self._add_folder)
        menu.addSeparator()
        tm=menu.addMenu(L("theme"));tm.setStyleSheet(bms())
        da=tm.addAction("Dark");da.setCheckable(True);da.setChecked(self.theme=="dark");da.triggered.connect(lambda:self._st("dark"))
        la=tm.addAction("Light");la.setCheckable(True);la.setChecked(self.theme=="light");la.triggered.connect(lambda:self._st("light"))
        lm=menu.addMenu(L("language"));lm.setStyleSheet(bms())
        ra=lm.addAction("Romana");ra.setCheckable(True);ra.setChecked(self.lang=="ro");ra.triggered.connect(lambda:self._sl("ro"))
        ea=lm.addAction("English");ea.setCheckable(True);ea.setChecked(self.lang=="en");ea.triggered.connect(lambda:self._sl("en"))
        menu.addSeparator()
        sa=menu.addAction(L("start_with_windows"));sa.setCheckable(True);sa.setChecked(self._is_startup())
        sa.triggered.connect(lambda c:self._toggle_startup(c))
        menu.addSeparator()
        menu.addAction(L("close")).triggered.connect(self.app.quit)
        self.tray.setContextMenu(menu)

    def _st(self,n): self.theme=n;set_theme(n);self.app.setStyleSheet(btt());self._save_config();self._rebuild_menu()
    def _sl(self,l): self.lang=l;set_lang(l);self._save_config();self._rebuild_menu()

    def _on_tray(self,reason):
        if reason==QSystemTrayIcon.ActivationReason.Trigger: self._show()

    def _show(self):
        # Close existing
        if self._popup and self._popup.isVisible(): self._popup.close(); self._popup=None; return
        if self._file_popup and self._file_popup.isVisible(): self._file_popup.close(); self._file_popup=None

        # Auto-open: if single folder, skip folder list and open stack directly
        if len(self.folders) == 1:
            fp = self.folders[0]["path"]
            geo = QApplication.primaryScreen().availableGeometry()
            cursor = QCursor.pos()
            # Create a fake anchor rect near tray
            fake_rect = QRect(cursor.x()+10, geo.bottom()-400, 0, 400)
            self._file_popup = FileStackPopup(fp, self, fake_rect)
            self._file_popup.show()
            return

        self._popup = FolderPanel(self)
        self._popup.show_near_tray()

    def _on_folder_color(self,fp,nc):
        for f in self.folders:
            if f["path"]==fp:f["color"]=nc;break
        self._save_config()

    def _add_folder(self):
        f=QFileDialog.getExistingDirectory(None,L("choose_folder"))
        if f:
            if any(x["path"]==f for x in self.folders):return
            self.folders.append({"path":f,"name":Path(f).name,"color":DEFAULT_FOLDER_COLOR})
            self._save_config()

    def _remove_folder(self,fp):self.folders=[f for f in self.folders if f["path"]!=fp];self._save_config()

    def _save_config(self):
        with open(CONFIG_FILE,"w",encoding="utf-8") as f:
            json.dump({"folders":self.folders,"view_mode":self.view_mode,"sort_key":self.sort_key,
                        "sort_dir":self.sort_dir,"theme":self.theme,"lang":self.lang},f,indent=2,ensure_ascii=False)

    def _load_config(self):
        if CONFIG_FILE.exists():
            try:
                d=json.load(open(CONFIG_FILE,"r",encoding="utf-8"))
                self.folders=d.get("folders",[]);self.view_mode=d.get("view_mode","grid")
                self.sort_key=d.get("sort_key","name");self.sort_dir=d.get("sort_dir","asc")
                self.theme=d.get("theme","dark");self.lang=d.get("lang","ro")
            except:pass

    def _rp(self,fn):
        if hasattr(sys,'_MEIPASS'):return os.path.join(sys._MEIPASS,fn)
        return os.path.join(os.path.dirname(os.path.abspath(__file__)),fn)

    def _startup_path(self):
        return Path(os.environ.get("APPDATA",""))/"Microsoft"/"Windows"/"Start Menu"/"Programs"/"Startup"/"FolderStacks.lnk"
    def _is_startup(self):return self._startup_path().exists()
    def _toggle_startup(self,enable):
        sp=self._startup_path()
        if enable:
            try:
                if getattr(sys,'frozen',False):
                    t=sys.executable;ps=f'$ws=New-Object -ComObject WScript.Shell;$s=$ws.CreateShortcut("{sp}");$s.TargetPath="{t}";$s.WorkingDirectory="{os.path.dirname(t)}";$s.Save()'
                else:
                    t=sys.executable;sc=os.path.abspath(__file__)
                    ps=f'$ws=New-Object -ComObject WScript.Shell;$s=$ws.CreateShortcut("{sp}");$s.TargetPath="{t}";$s.Arguments="""{sc}""";$s.WorkingDirectory="{os.path.dirname(sc)}";$s.Save()'
                subprocess.run(["powershell","-Command",ps],capture_output=True)
            except:pass
        else:
            try:sp.unlink(missing_ok=True)
            except:pass
        self._rebuild_menu()

    def run(self):sys.exit(self.app.exec())

if __name__=="__main__":FolderStacksApp().run()
