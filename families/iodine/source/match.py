import os
import json,re,sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'names.py')).read())
LOW={k.lower():k for k in B}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'extra.py')).read())
WHOLE={ # Segoe base name -> Fluent base name (curated)
'GlobalNavButton':'Navigation','GlobalNavigationButton':'Navigation','Setting':'Settings','Cancel':'Dismiss','Clear':'Dismiss','ChromeClose':'Dismiss',
'More':'MoreHorizontal','Remove':'Subtract','Back':'ArrowLeft','Forward':'ArrowRight','Up':'ArrowUp','Down':'ArrowDown','Refresh':'ArrowClockwise',
'Sync':'ArrowSync','Redo':'ArrowRedo','Undo':'ArrowUndo','Download':'ArrowDownload','Upload':'ArrowUpload','Import':'ArrowImport','Export':'ArrowExport',
'Shuffle':'ArrowShuffle','RepeatAll':'ArrowRepeatAll','RepeatOne':'ArrowRepeat1','Rotate':'ArrowRotateClockwise','Sort':'ArrowSort','Reply':'ArrowReply',
'MailReply':'ArrowReply','MailReplyAll':'ArrowReplyAll','MailForward':'ArrowForward','Contact':'Person','Contact2':'Person','OtherUser':'Person',
'People':'People','Accounts':'PersonAccounts','AddFriend':'PersonAdd','BlockContact':'PersonProhibited','SwitchUser':'PersonSwap','Admin':'PersonKey',
'Accept':'Checkmark','CheckMark':'Checkmark','Completed':'CheckmarkCircle','ChromeMinimize':'Subtract','ChromeMaximize':'Maximize','ChromeRestore':'SquareMultiple',
'FullScreen':'FullScreenMaximize','BackToWindow':'FullScreenMinimize','ChromeFullScreen':'FullScreenMaximize','ChromeBackToWindow':'FullScreenMinimize',
'ChromeBack':'ArrowLeft','Mute':'SpeakerMute','Volume':'Speaker2','Volume0':'Speaker0','Volume1':'Speaker1','Volume2':'Speaker2','Volume3':'Speaker2',
'Microphone':'Mic','Lock':'LockClosed','Unlock':'LockOpen','Pinned':'Pin','Unpin':'PinOff','Help':'QuestionCircle','Unknown':'Question','Error':'ErrorCircle',
'ErrorBadge':'ErrorCircle','Info2':'Info','Photo':'Image','Picture':'Image','BrowsePhotos':'ImageMultiple','PhotoCollection':'ImageMultiple','Paste':'ClipboardPaste',
'SaveAs':'SaveEdit','SaveLocal':'Save','Page':'Document','PageAdd':'DocumentAdd','OpenFile':'FolderOpen','NewFolder':'FolderAdd','MoveToFolder':'FolderArrowRight',
'SyncFolder':'FolderSync','Like':'ThumbLike','Dislike':'ThumbDislike','LikeDislike':'ThumbLike','Bold':'TextBold','Italic':'TextItalic','Underline':'TextUnderline',
'Font':'TextFont','FontSize':'TextFontSize','FontColor':'TextColor','AlignLeft':'TextAlignLeft','AlignCenter':'TextAlignCenter','AlignRight':'TextAlignRight',
'BulletedList':'TextBulletList','Webcam':'Camera','Webcam2':'Camera','Headphone':'Headphones','Speakers':'Speaker2','Phone':'Call','HangUp':'CallEnd',
'IncomingCall':'CallInbound','Wifi':'Wifi1','Wifi1':'Wifi4','Wifi2':'Wifi3','Wifi3':'Wifi2','Brightness':'BrightnessHigh','Light':'Lightbulb','World':'Globe',
'Globe':'Globe','MapPin':'Location','MapPin2':'Location','Car':'VehicleCar','Bus':'VehicleBus','Train':'VehicleSubway','Ferry':'VehicleShip','Walk':'PersonWalking',
'ShoppingCart':'Cart','Shop':'ShoppingBag','Bank':'BuildingBank','Health':'Heart','Robot':'Bot','Message':'Chat','ChatBubbles':'ChatMultiple','Memo':'Note',
'QuickNote':'NoteEdit','Contrast':'DarkTheme','Emoji2':'Emoji','Zoom':'ZoomIn','View':'Eye','Preview':'Eye','ViewAll':'Grid','AllApps':'Apps','TaskView':'TaskListSquareLtr',
'Package':'Box','Education':'HatGraduation','Game':'Games','GameConsole':'Games','PowerButton':'Power','Printer3D':'Print','Print':'Print','ProtectedDocument':'DocumentLock',
'Permissions':'ShieldKeyhole','Bookmarks':'BookmarkMultiple','Read':'MailRead','Characters':'TextT','Sensor':'Radar','Projector':'ProjectionScreen','Mouse':'Cursor',
'TouchPointer':'HandLeft','Touch':'HandLeft','Network':'Globe','Ethernet':'PlugConnected','StorageOptical':'Cd','Smartcard':'Payment','PaymentCard':'Payment',
'Diagnostic':'Stethoscope','Equalizer':'Options','Processing':'ArrowSync','ReportDocument':'DocumentData','AreaChart':'DataArea','CheckList':'TaskListLtr',
'Calculator':'Calculator','Movies':'MoviesAndTv','MusicAlbum':'MusicNote2','MusicInfo':'MusicNote1','Audio':'MusicNote2','Streaming':'Live','LightningBolt':'Flash',
'Label':'Tag','Tag':'Tag','Recent':'History','History':'History','Work':'Briefcase','Construction':'WrenchScrewdriver','Repair':'Wrench','Manage':'Wrench',
'Dictionary':'BookLetter','Library':'Library','Directions':'Directions','Leaf':'Leaf','Priority':'Important','Flag':'Flag','Important':'Important','Attach':'Attach',
'Link':'Link','Switch':'ArrowSwap','Go':'ArrowRight','Click':'CursorClick','SelectAll':'SelectAllOn','ClearSelection':'SelectAllOff','Trim':'Cut','Crop':'Crop',
'Annotation':'Comment','Comment':'Comment','Ruler':'Ruler','Pencil':'Pen','Marker':'Highlight','Highlight':'Highlight','Handwriting':'Pen','EraseTool':'Eraser',
'FavoriteStar':'Star','FavoriteStarFill':'Star','UnfavoriteStarSolid':'StarOff','Unfavorite':'StarOff','HalfStarLeft':'StarHalf','Favicon':'Globe','FavoriteList':'StarLineHorizontal3',
'InPrivate':'EyeOff','ReadingMode':'ReadingMode','Shield':'Shield','DefenderApp':'Shield','Blocked':'Prohibited','Blocked2':'Prohibited','Asterisk':'Asterisk',
'CommandPrompt':'WindowConsole','NewWindow':'WindowNew','OpenInNewWindow':'Open','OpenWith':'Open','TVMonitor':'Tv','PC1':'Desktop','Devices':'Phone','Devices2':'DeviceMeetingRoom',
'CellPhone':'Phone','MobileTablet':'Tablet','Keyboard':'Keyboard','KeyboardClassic':'Keyboard','KeyboardStandard':'Keyboard','KeyboardDismiss':'KeyboardDock',
'ContactInfo':'ContactCard','PhoneBook':'BookContacts','Slideshow':'Slideshow','Trophy':'Trophy','Gift':'Gift','Cloud':'Cloud','Airplane':'Airplane','Bluetooth':'Bluetooth',
'Vibrate':'PhoneVibrate','RingerSilent':'AlertOff','QuietHours':'WeatherMoon','Ringer':'Alert','Alarm':'Alert','ActionCenter':'Alert','ActionCenterNotification':'AlertBadge',
'VPN':'ShieldLock','InternetSharing':'Wifi1','Connect':'PlugConnected','ParkingLocation':'VehicleCar','IncidentTriangle':'Warning','Warning':'Warning','Accident':'Warning',
'StartPoint':'Location','EndPoint':'Location','StopPoint':'Location','MapLayers':'Layer','MapDirections':'Directions','SDCard':'Storage','Stopwatch':'Timer','Timer':'Timer',
'GotoToday':'CalendarToday','Calendar':'Calendar','CalendarDay':'CalendarDay','CalendarWeek':'CalendarWeekNumbers','Clock':'Clock','Mail':'Mail','Send':'Send','Camera':'Camera',
'Video':'Video','RotateCamera':'CameraSwitch','AttachCamera':'CameraAdd','Caption':'ClosedCaption','CC':'ClosedCaption','Play':'Play','Pause':'Pause','Stop':'Stop',
'Previous':'Previous','Next':'Next','Record':'Record','Record2':'Record','FastForward':'FastForward','Rewind':'Rewind','Home':'Home','Search':'Search','Filter':'Filter',
'Copy':'Copy','Cut':'Cut','Delete':'Delete','Edit':'Edit','Share':'Share','Save':'Save','Folder':'Folder','Document':'Document','Add':'Add','Emoji':'Emoji','Pin':'Pin',
'ZoomIn':'ZoomIn','ZoomOut':'ZoomOut','People':'People','Contact':'Person','Globe':'Globe','Map':'Map','Location':'Location','Tablet':'Tablet','Laptop':'Laptop',
'Printer':'Print','Scan':'Scan','Code':'Code','Bug':'Bug','Sound':'Speaker2','Settings':'Settings','Info':'Info','Shop':'ShoppingBag','Coffee':'DrinkCoffee','Calories':'Food',
'Lightbulb':'Lightbulb','Feedback':'PersonFeedback','FeedbackApp':'PersonFeedback','Beta':'Beaker','Component':'PuzzlePiece','Puzzle':'PuzzlePiece','Wire':'PlugDisconnected',
'Input':'Keyboard','Process':'Settings','Personalize':'PaintBrush','TimeLanguage':'LocalLanguage','EaseOfAccess':'Accessibility','UpdateRestore':'ArrowRepeatAll',
'Effects':'Sparkle','AspectRatio':'RatioOneToOne','DataSense':'DataUsage','Move':'ArrowMove','Ruler':'Ruler','DockLeft':'PanelLeft','DockRight':'PanelRight','DockBottom':'PanelBottom',
'ClosePane':'PanelLeftContract','OpenPane':'PanelLeftExpand','SidePanelOpen':'PanelRightExpand','ExpandTile':'ArrowExpand','MiniExpand':'ArrowMaximize','ReturnToWindow':'ArrowMinimize',
'TwoPage':'BookOpen','FitPage':'PageFit','Bookmark':'Bookmark','PasswordKeyShow':'Eye','PasswordKeyHide':'EyeOff','Key':'Key','Permission':'Key','ShieldLock':'ShieldLock',
'Download':'ArrowDownload','World':'Globe','Weather':'WeatherPartlyCloudyDay','Sunny':'WeatherSunny','Mostly Cloudy':'WeatherCloudy','Rain':'WeatherRain','Snow':'WeatherSnow',
'Thunderstorm':'WeatherThunderstorm','Fog':'WeatherFog','Cloudy':'WeatherCloudy','PartlyCloudyDay':'WeatherPartlyCloudyDay','PartlyCloudyNight':'WeatherPartlyCloudyNight',
'ClearNight':'WeatherMoon','Hail':'WeatherHailDay','Squalls':'WeatherSqualls','BuildingEnergy':'BuildingFactory','Delivery':'VehicleTruck','Group':'People','Family':'People',
'Volume':'Speaker2','Headset':'HeadsetVr','Megaphone':'Megaphone','Trackers':'EyeTracking','Fingerprint':'Fingerprint','FaceID':'PersonCircle','PIN':'Password','QRCode':'QrCode',
'Cafe':'DrinkCoffee','Fuel':'GasPump','Hospital':'BuildingHospital','Flashlight':'Flashlight','Settings':'Settings','Calculator':'Calculator','Ink':'Pen','Inking':'Pen',
'Hide':'EyeOff','Unknown':'Question','StatusCircle':'Circle','CircleRing':'Circle','CircleFill':'Circle','RadioBtnOff':'RadioButton','RadioBtnOn':'RadioButton','RadioBullet':'Circle',
'CheckboxComposite':'CheckboxChecked','Checkbox':'CheckboxUnchecked','CheckboxFill':'CheckboxUnchecked','CheckboxIndeterminate':'CheckboxIndeterminate',
'Stop':'Stop','Phone':'Call','Translate':'Translate','Globe2':'Globe','Smartphone':'Phone','AccountManagement':'PersonSettings','ContactSolid':'Person',
}
TOK={'Chevron':'Chevron','Cancel':'Dismiss','Remove':'Subtract','Contact':'Person','User':'Person','Mail':'Mail','Picture':'Image','Photo':'Image','Page':'Document',
     'Volume':'Speaker','Sync':'ArrowSync','Refresh':'ArrowClockwise','Back':'ArrowLeft','Forward':'ArrowRight','Microphone':'Mic','Setting':'Settings','Help':'Question'}
STRIP_SUFFIX=['Solid','Fill','Filled','Legacy','Sm','Small','Med','Md','Mirrored','Bold','Light']
def norm(n):
    style='Regular'; mir=False; s=n
    changed=True
    while changed:
        changed=False
        for suf in STRIP_SUFFIX:
            if s.endswith(suf) and len(s)>len(suf)+1:
                if suf in('Solid','Fill','Filled'): style='Filled'
                if suf=='Mirrored': mir=True
                s=s[:-len(suf)]; changed=True
    return s,style,mir
def find(n):
    s,style,mir=norm(n)
    tries=[]
    if n in EXTRA: tries.append((EXTRA[n],'whole'))
    if s in EXTRA: tries.append((EXTRA[s],'whole'))
    nn=numeric(n) or numeric(s)
    if nn: tries.append((nn,'whole'))
    if n in WHOLE: tries.append((WHOLE[n],'whole'))
    if s in WHOLE: tries.append((WHOLE[s],'whole'))
    tries.append((s,'exact'))
    toks=re.findall(r'[A-Z]+(?![a-z])|[A-Z][a-z]*|\d+',s)
    t2=''.join(TOK.get(t,t) for t in toks)
    tries.append((t2,'token'))
    for pre in ('Arrow','Text','Person','Document','Folder','Weather','Vehicle','Battery'):
        tries.append((pre+s,'prefix'))
    for cand,how in tries:
        k=LOW.get(cand.lower())
        if k: return k,style,mir,how
    return None,style,mir,None
if __name__=='__main__':
    res={}
    import collections; cnt=collections.Counter()
    for c,(a,b) in slots.items():
        k,style,mir,how=find(a or b)
        if k is None and b and a and b!=a: k,style,mir,how=find(b)
        cnt[how]+=1
        if k: res['%04X'%c]=dict(segoe=a,mdl2=b,fluent=k,style=style,mirror=mir,how=how)
    print(cnt, len(res))
    json.dump(res,open('auto_map.json','w'),indent=0)
