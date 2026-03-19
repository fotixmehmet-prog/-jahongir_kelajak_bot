import os, json, logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ConversationHandler, ContextTypes, filters

TOKEN = "8761711396:AAGIgwL_mqfIwhesLIvX5L5fD6Kl-iRA3PM"
ADMIN_IDS = [8438990034]
DB_FILE = "kvt_db.json"
logging.basicConfig(level=logging.INFO)

TUMANLAR = [
    "🏙 Termiz", "🏘 Denov", "🌄 Sherobod", "🌿 Uzun",
    "⛰ Sariosiyo", "🏔 Boysun", "🌾 Qumqo'rg'on",
    "🌻 Jarqo'rg'on", "🌊 Muzrabot", "🌸 Oltinsoy",
    "⚡ Angor", "🏡 Bandixon", "🌳 Sho'rchi",
]

MAHALLALAR = {
    "🏙 Termiz": ["Termiz shahri","Pattakesar","Ko'hna Termiz","Hayrobod","Mirshodi","Beshqo'ton"],
    "🏘 Denov": ["Denov shahri","Bozortepa","Yangi Denov","Oqtepa","Xo'jaobod","Qorasaroy"],
    "🌄 Sherobod": ["Sherobod shahri","Uchqizil","Xo'jaipok","Talashqon","Qorovulbozor","Markaziy"],
    "🌿 Uzun": ["Uzun shahri","Oqbuloq","Yangi Uzun","Langar","Qorachop","Markaziy"],
    "⛰ Sariosiyo": ["Sariosiyo shahri","Qorabog'","Xonobod","Jartepa","Oqdaryo","Markaziy"],
    "🏔 Boysun": ["Boysun shahri","Machay","Ko'hna Boysun","Zartepa","Sangardak","Markaziy"],
    "🌾 Qumqo'rg'on": ["Qumqo'rg'on shahri","Ellikqal'a","Yangiobod","Qoratosh","Oqdaryo","Markaziy"],
    "🌻 Jarqo'rg'on": ["Jarqo'rg'on shahri","Oqtosh","Ko'kdala","Qiziriq","G'alcha","Markaziy"],
    "🌊 Muzrabot": ["Muzrabot shahri","Yangiyer","Oqtepa","Guliston","Qorabog'","Markaziy"],
    "🌸 Oltinsoy": ["Oltinsoy shahri","Xo'jaobod","Yangi Oltinsoy","Qoratosh","Oqdaryo","Markaziy"],
    "⚡ Angor": ["Angor shahri","Yangi Angor","Ko'ktepa","Oqdaryo","Qorabog'","Markaziy"],
    "🏡 Bandixon": ["Bandixon shahri","Yangi Bandixon","Qorabog'","Oqtepa","Guliston","Markaziy"],
    "🌳 Sho'rchi": ["Sho'rchi shahri","Yangi Sho'rchi","Oqtosh","Ko'kdala","Qorabog'","Markaziy"],
}

(
    BOSH, # Bosh menyu
    # Elon turi
    ELON_TUR,
    # kVt ijara
    KVT_IJ_TUMAN, KVT_IJ_MAHALLA, KVT_IJ_PAKET,
    KVT_IJ_MIQDOR, KVT_IJ_NARX, KVT_IJ_SHART,
    KVT_IJ_MEDIA, KVT_IJ_LOK, KVT_IJ_KONTAKT,
    # Uy ijara
    UY_IJ_TUMAN, UY_IJ_MAHALLA, UY_IJ_TUR,
    UY_IJ_XONA, UY_IJ_PAKET, UY_IJ_NARX,
    UY_IJ_SHART, UY_IJ_MEDIA, UY_IJ_LOK, UY_IJ_KONTAKT,
    # Uy sotish
    UY_SOT_TUMAN, UY_SOT_MAHALLA, UY_SOT_TUR,
    UY_SOT_XONA, UY_SOT_NARX, UY_SOT_YILLIK,
    UY_SOT_FOIZ, UY_SOT_SHART, UY_SOT_MEDIA,
    UY_SOT_LOK, UY_SOT_KONTAKT,
    # kVt sotish
    KVT_SOT_TUMAN, KVT_SOT_MAHALLA, KVT_SOT_MIQDOR,
    KVT_SOT_NARX, KVT_SOT_SHART, KVT_SOT_MEDIA,
    KVT_SOT_LOK, KVT_SOT_KONTAKT,
    # Qidirish
    QID_TUR, QID_TUMAN, QID_MAHALLA,
    # Baho
    BAHO,
) = range(44)

# ═══════════════════════════════
#          DATABASE
# ═══════════════════════════════
def db_load():
    if not os.path.exists(DB_FILE):
        db = {"elonlar":[],"counter":0,"bloklangan":[],"users":[]}
        db_save(db)
        return db
    with open(DB_FILE,"r",encoding="utf-8") as f:
        return json.load(f)

def db_save(d):
    with open(DB_FILE,"w",encoding="utf-8") as f:
        json.dump(d,f,ensure_ascii=False,indent=2)

def reg(user):
    db=db_load()
    if user.id not in [u["id"] for u in db["users"]]:
        db["users"].append({"id":user.id,"ism":user.first_name,"username":user.username or "","sana":datetime.now().strftime("%d.%m.%Y")})
        db_save(db)

def blocked(uid):
    return uid in db_load().get("bloklangan",[])

# ═══════════════════════════════
#        KLAVIATURALAR
# ═══════════════════════════════
def bosh_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⚡ kVt Ijaraga berish", callback_data="e_kvt_ij"),
         InlineKeyboardButton("🏠 Uy/Dom Ijaraga", callback_data="e_uy_ij")],
        [InlineKeyboardButton("💰 Uy/Dom Sotish", callback_data="e_uy_sot"),
         InlineKeyboardButton("⚡ kVt Sotish", callback_data="e_kvt_sot")],
        [InlineKeyboardButton("🔍 Qidirish", callback_data="qid")],
        [InlineKeyboardButton("📄 Mening elonlarim", callback_data="men"),
         InlineKeyboardButton("🏆 Top", callback_data="top")],
    ])

def tuman_kb(pfx):
    rows=[]
    for i in range(0,len(TUMANLAR),2):
        r=[InlineKeyboardButton(TUMANLAR[i],callback_data=pfx+TUMANLAR[i])]
        if i+1<len(TUMANLAR):
            r.append(InlineKeyboardButton(TUMANLAR[i+1],callback_data=pfx+TUMANLAR[i+1]))
        rows.append(r)
    rows.append([InlineKeyboardButton("🔙 Orqaga",callback_data="bosh")])
    return InlineKeyboardMarkup(rows)

def mahalla_kb(tuman,pfx):
    ml=MAHALLALAR.get(tuman,[])
    rows=[]
    for i in range(0,len(ml),2):
        r=[InlineKeyboardButton(ml[i],callback_data=pfx+ml[i])]
        if i+1<len(ml):
            r.append(InlineKeyboardButton(ml[i+1],callback_data=pfx+ml[i+1]))
        rows.append(r)
    rows.append([InlineKeyboardButton("🔙 Orqaga",callback_data="bosh")])
    return InlineKeyboardMarkup(rows)

def paket_kb(pfx):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⏰ Soatlik",callback_data=pfx+"soatlik")],
        [InlineKeyboardButton("📅 Kunlik",callback_data=pfx+"kunlik")],
        [InlineKeyboardButton("🗓 Oylik",callback_data=pfx+"oylik")],
        [InlineKeyboardButton("🔙 Orqaga",callback_data="bosh")],
    ])

def uy_tur_kb(pfx):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏡 Hovli",callback_data=pfx+"hovli"),
         InlineKeyboardButton("🏢 Dom/Kvartira",callback_data=pfx+"dom")],
        [InlineKeyboardButton("🏪 Tijorat",callback_data=pfx+"tijorat"),
         InlineKeyboardButton("🏭 Sanoat",callback_data=pfx+"sanoat")],
        [InlineKeyboardButton("🔙 Orqaga",callback_data="bosh")],
    ])

def xona_kb(pfx):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("1 xona",callback_data=pfx+"1"),
         InlineKeyboardButton("2 xona",callback_data=pfx+"2"),
         InlineKeyboardButton("3 xona",callback_data=pfx+"3")],
        [InlineKeyboardButton("4 xona",callback_data=pfx+"4"),
         InlineKeyboardButton("5 xona",callback_data=pfx+"5"),
         InlineKeyboardButton("5+ xona",callback_data=pfx+"5+")],
        [InlineKeyboardButton("Hovli (xonasiz)",callback_data=pfx+"hovli")],
    ])

def shart_kb(tanlangan,done_pfx="sh_done"):
    shartlar=["✅ Hisoblagich bor","✅ Uzilish yo'q","✅ 24/7 ishlaydi",
              "✅ Shartnoma bilan","✅ Darhol ulanish","✅ Kafolat bor",
              "✅ Gaz bor","✅ Suv 24/7","✅ Internet bor","✅ Konditsioner"]
    rows=[]
    for i in range(0,len(shartlar),2):
        s1=shartlar[i]; l1=("☑ " if s1 in tanlangan else "")+s1
        r=[InlineKeyboardButton(l1,callback_data="sh_"+str(i))]
        if i+1<len(shartlar):
            s2=shartlar[i+1]; l2=("☑ " if s2 in tanlangan else "")+s2
            r.append(InlineKeyboardButton(l2,callback_data="sh_"+str(i+1)))
        rows.append(r)
    rows.append([InlineKeyboardButton("✅ Tayyor — Davom etish",callback_data=done_pfx)])
    return InlineKeyboardMarkup(rows)

SHARTLAR_LIST=["✅ Hisoblagich bor","✅ Uzilish yo'q","✅ 24/7 ishlaydi",
               "✅ Shartnoma bilan","✅ Darhol ulanish","✅ Kafolat bor",
               "✅ Gaz bor","✅ Suv 24/7","✅ Internet bor","✅ Konditsioner"]

def media_kb():
    return InlineKeyboardMarkup([[InlineKeyboardButton("✅ Mediasiz davom etish",callback_data="md_done")]])

def lok_kb():
    return ReplyKeyboardMarkup(
        [[KeyboardButton("📍 Lokatsiya yuborish",request_location=True)],
         [KeyboardButton("⏭ O'tkazib yuborish")]],
        resize_keyboard=True,one_time_keyboard=True)

# ═══════════════════════════════
#         BOSH MENYU
# ═══════════════════════════════
async def bosh_show(update,context,edit=False):
    txt=(
        "🌟 *Surxandaryo Bozori*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "Surxondaryo viloyati bo'yicha:\n"
        "• ⚡ kVt ijaraga berish va sotish\n"
        "• 🏠 Uy-joy ijaraga berish va sotish\n\n"
        "👇 Nima qilmoqchisiz?"
    )
    if update.callback_query and edit:
        try: await update.callback_query.edit_message_text(txt,reply_markup=bosh_kb(),parse_mode="Markdown")
        except: await update.effective_message.reply_text(txt,reply_markup=bosh_kb(),parse_mode="Markdown")
    else:
        await update.effective_message.reply_text(txt,reply_markup=bosh_kb(),parse_mode="Markdown")
    return BOSH

async def start(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if blocked(update.effective_user.id):
        await update.message.reply_text("⛔ Siz botdan bloklangansiz!")
        return ConversationHandler.END
    reg(update.effective_user)
    context.user_data.clear()
    return await bosh_show(update,context)

async def bosh_cb(update:Update,context:ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    context.user_data.clear()
    return await bosh_show(update,context,edit=True)

# ═══════════════════════════════
#       YORDAMCHI FUNKSIYA
# ═══════════════════════════════
async def media_qabul(update,context,keyingi_holat):
    media=context.user_data.get("media",[])
    if update.message.photo:
        media.append({"tur":"photo","id":update.message.photo[-1].file_id})
        context.user_data["media"]=media
        await update.message.reply_text("✅ "+str(len(media))+" ta rasm yuklandi. Yana yuklang yoki davom eting:",reply_markup=media_kb())
        return keyingi_holat
    elif update.message.video:
        media.append({"tur":"video","id":update.message.video.file_id})
        context.user_data["media"]=media
        await update.message.reply_text("✅ "+str(len(media))+" ta media. Yana yuklang yoki davom eting:",reply_markup=media_kb())
        return keyingi_holat
    return keyingi_holat

def elon_saqlash(user,context,qoshimcha={}):
    db=db_load()
    db["counter"]+=1
    elon={
        "id":db["counter"],
        "user_id":user.id,
        "username":user.username or "",
        "tuman":context.user_data.get("tuman",""),
        "mahalla":context.user_data.get("mahalla",""),
        "shartlar":context.user_data.get("shartlar",[]),
        "media":context.user_data.get("media",[]),
        "lok":context.user_data.get("lok"),
        "sana":datetime.now().strftime("%d.%m.%Y %H:%M"),
        "baholar":[],
        "faol":True,
    }
    elon.update(qoshimcha)
    db["elonlar"].append(elon)
    db_save(db)
    return elon

def lok_txt(elon):
    if elon.get("lok"):
        return "\n🗺 [Xaritada ko'rish](https://maps.google.com/?q="+str(elon["lok"]["lat"])+","+str(elon["lok"]["lon"])+")"
    return ""

def shart_txt(elon):
    sh=elon.get("shartlar",[])
    return "\n".join(sh) if sh else "—"

# ═══════════════════════════════
#        kVt IJARAGA BERISH
# ═══════════════════════════════
async def kvt_ij_start(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data.clear()
    context.user_data.update({"tur":"kvt_ijara","media":[],"shartlar":[]})
    await q.edit_message_text(
        "⚡ *kVt Ijaraga Berish*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "📍 *1-qadam:* Tuman tanlang",
        reply_markup=tuman_kb("ki_t_"),parse_mode="Markdown")
    return KVT_IJ_TUMAN

async def kvt_ij_tuman(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["tuman"]=q.data.replace("ki_t_","")
    await q.edit_message_text(
        "⚡ *kVt Ijaraga Berish*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🏘 *2-qadam:* Mahalla tanlang\n\nTuman: *"+context.user_data["tuman"]+"*",
        reply_markup=mahalla_kb(context.user_data["tuman"],"ki_m_"),parse_mode="Markdown")
    return KVT_IJ_MAHALLA

async def kvt_ij_mahalla(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["mahalla"]=q.data.replace("ki_m_","")
    await q.edit_message_text(
        "⚡ *kVt Ijaraga Berish*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "📦 *3-qadam:* Ijara turi tanlang",
        reply_markup=paket_kb("ki_p_"),parse_mode="Markdown")
    return KVT_IJ_PAKET

async def kvt_ij_paket(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    paket=q.data.replace("ki_p_","")
    paket_nom={"soatlik":"⏰ Soatlik","kunlik":"📅 Kunlik","oylik":"🗓 Oylik"}.get(paket,paket)
    context.user_data["paket"]=paket
    context.user_data["paket_nom"]=paket_nom
    await q.edit_message_text(
        "⚡ *4-qadam:* kVt Miqdori\n\n"
        "📍 "+context.user_data["tuman"]+" / "+context.user_data["mahalla"]+"\n"
        "📦 "+paket_nom+"\n\n"
        "Necha kVt ijaraga berasiz?\n_(Masalan: 5, 10, 15, 20)_",
        parse_mode="Markdown")
    return KVT_IJ_MIQDOR

async def kvt_ij_miqdor(update:Update,context:ContextTypes.DEFAULT_TYPE):
    context.user_data["miqdor"]=update.message.text
    hint={"soatlik":"500 so'm/soat","kunlik":"5 000 so'm/kun","oylik":"80 000 so'm/oy"}.get(context.user_data.get("paket",""),"narx")
    await update.message.reply_text(
        "💰 *5-qadam:* Narx\n\nNarxini kiriting:\n_Masalan: "+hint+"_",
        parse_mode="Markdown")
    return KVT_IJ_NARX

async def kvt_ij_narx(update:Update,context:ContextTypes.DEFAULT_TYPE):
    context.user_data["narx"]=update.message.text
    context.user_data["shartlar"]=[]
    await update.message.reply_text(
        "📋 *6-qadam:* Sharoitlar\n\nKerakli sharoitlarni tanlang:",
        reply_markup=shart_kb([]),parse_mode="Markdown")
    return KVT_IJ_SHART

async def kvt_ij_shart(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    if q.data=="sh_done":
        await q.edit_message_text(
            "📸 *7-qadam:* Rasm/Video\n\nRasm yoki video yuboring _(5 tagacha)_\nYoki davom eting:",
            reply_markup=media_kb(),parse_mode="Markdown")
        return KVT_IJ_MEDIA
    idx=int(q.data.replace("sh_",""))
    sh=SHARTLAR_LIST[idx]
    shartlar=context.user_data.get("shartlar",[])
    if sh in shartlar: shartlar.remove(sh)
    else: shartlar.append(sh)
    context.user_data["shartlar"]=shartlar
    await q.edit_message_text(
        "📋 *6-qadam:* Sharoitlar\n\nTanlangan: "+str(len(shartlar))+" ta\n\nYana tanlang yoki ✅ Tayyor bosing:",
        reply_markup=shart_kb(shartlar),parse_mode="Markdown")
    return KVT_IJ_SHART

async def kvt_ij_media(update:Update,context:ContextTypes.DEFAULT_TYPE):
    return await media_qabul(update,context,KVT_IJ_MEDIA)

async def kvt_ij_media_done(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    await q.edit_message_text("🗺 *8-qadam:* Lokatsiya\n\nJoylashuvni yuboring:",parse_mode="Markdown")
    await update.effective_message.reply_text("📍",reply_markup=lok_kb())
    return KVT_IJ_LOK

async def kvt_ij_lok(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.message.location:
        loc=update.message.location
        context.user_data["lok"]={"lat":loc.latitude,"lon":loc.longitude}
    else: context.user_data["lok"]=None
    await update.message.reply_text(
        "📞 *9-qadam:* Kontakt\n\nTelefon yoki @username:",
        reply_markup=ReplyKeyboardRemove(),parse_mode="Markdown")
    return KVT_IJ_KONTAKT

async def kvt_ij_kontakt(update:Update,context:ContextTypes.DEFAULT_TYPE):
    elon=elon_saqlash(update.effective_user,context,{
        "tur":"kvt_ijara",
        "paket":context.user_data.get("paket",""),
        "paket_nom":context.user_data.get("paket_nom",""),
        "miqdor":context.user_data.get("miqdor",""),
        "narx":context.user_data.get("narx",""),
        "kontakt":update.message.text,
    })
    await update.message.reply_text(
        "✅ *Elon joylashtirildi!*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🆔 #"+str(elon["id"])+" | ⚡ kVt Ijara | "+elon["paket_nom"]+"\n"
        "📍 "+elon["tuman"]+" / "+elon["mahalla"]+"\n"
        "⚡ "+elon["miqdor"]+" kVt | 💰 "+elon["narx"]+"\n"
        "📋 Sharoitlar:\n"+shart_txt(elon)+"\n"
        "📞 "+elon["kontakt"]+" | 📸 "+str(len(elon["media"]))+" ta"
        +lok_txt(elon)+"\n\n🔔 Ijarachilar siz bilan bog'lanadi!",
        parse_mode="Markdown")
    return await bosh_show(update,context)

# ═══════════════════════════════
#       UY/DOM IJARAGA BERISH
# ═══════════════════════════════
async def uy_ij_start(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data.clear()
    context.user_data.update({"tur":"uy_ijara","media":[],"shartlar":[]})
    await q.edit_message_text(
        "🏠 *Uy/Dom Ijaraga Berish*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "📍 *1-qadam:* Tuman tanlang",
        reply_markup=tuman_kb("ui_t_"),parse_mode="Markdown")
    return UY_IJ_TUMAN

async def uy_ij_tuman(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["tuman"]=q.data.replace("ui_t_","")
    await q.edit_message_text(
        "🏠 *Uy/Dom Ijaraga Berish*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🏘 *2-qadam:* Mahalla tanlang\n\nTuman: *"+context.user_data["tuman"]+"*",
        reply_markup=mahalla_kb(context.user_data["tuman"],"ui_m_"),parse_mode="Markdown")
    return UY_IJ_MAHALLA

async def uy_ij_mahalla(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["mahalla"]=q.data.replace("ui_m_","")
    await q.edit_message_text(
        "🏠 *3-qadam:* Mulk turi tanlang",
        reply_markup=uy_tur_kb("ui_tur_"),parse_mode="Markdown")
    return UY_IJ_TUR

async def uy_ij_tur(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    tur_map={"hovli":"🏡 Hovli","dom":"🏢 Dom/Kvartira","tijorat":"🏪 Tijorat","sanoat":"🏭 Sanoat"}
    context.user_data["mulk_tur"]=tur_map.get(q.data.replace("ui_tur_",""),"")
    await q.edit_message_text(
        "🚪 *4-qadam:* Xona soni tanlang",
        reply_markup=xona_kb("ui_x_"),parse_mode="Markdown")
    return UY_IJ_XONA

async def uy_ij_xona(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["xona"]=q.data.replace("ui_x_","")+" xona"
    await q.edit_message_text(
        "📦 *5-qadam:* Ijara turi tanlang",
        reply_markup=paket_kb("ui_p_"),parse_mode="Markdown")
    return UY_IJ_PAKET

async def uy_ij_paket(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    paket=q.data.replace("ui_p_","")
    paket_nom={"soatlik":"⏰ Soatlik","kunlik":"📅 Kunlik","oylik":"🗓 Oylik"}.get(paket,paket)
    context.user_data["paket"]=paket
    context.user_data["paket_nom"]=paket_nom
    await q.edit_message_text(
        "💰 *6-qadam:* Narx\n\n"
        "📍 "+context.user_data["tuman"]+" / "+context.user_data["mahalla"]+"\n"
        "🏠 "+context.user_data["mulk_tur"]+" | "+context.user_data["xona"]+"\n\n"
        "Narxini kiriting:\n_(Masalan: 1 500 000 so'm/oy)_",
        parse_mode="Markdown")
    return UY_IJ_NARX

async def uy_ij_narx(update:Update,context:ContextTypes.DEFAULT_TYPE):
    context.user_data["narx"]=update.message.text
    context.user_data["shartlar"]=[]
    await update.message.reply_text(
        "📋 *7-qadam:* Sharoitlar\n\nKerakli sharoitlarni tanlang:",
        reply_markup=shart_kb([]),parse_mode="Markdown")
    return UY_IJ_SHART

async def uy_ij_shart(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    if q.data=="sh_done":
        await q.edit_message_text(
            "📸 *8-qadam:* Rasm/Video\n\nUy rasmlari yuboring _(5 tagacha)_:",
            reply_markup=media_kb(),parse_mode="Markdown")
        return UY_IJ_MEDIA
    idx=int(q.data.replace("sh_",""))
    sh=SHARTLAR_LIST[idx]
    shartlar=context.user_data.get("shartlar",[])
    if sh in shartlar: shartlar.remove(sh)
    else: shartlar.append(sh)
    context.user_data["shartlar"]=shartlar
    await q.edit_message_text(
        "📋 *7-qadam:* Sharoitlar\n\nTanlangan: "+str(len(shartlar))+" ta\n\nYana tanlang yoki ✅ Tayyor bosing:",
        reply_markup=shart_kb(shartlar),parse_mode="Markdown")
    return UY_IJ_SHART

async def uy_ij_media(update:Update,context:ContextTypes.DEFAULT_TYPE):
    return await media_qabul(update,context,UY_IJ_MEDIA)

async def uy_ij_media_done(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    await q.edit_message_text("🗺 *9-qadam:* Lokatsiya",parse_mode="Markdown")
    await update.effective_message.reply_text("📍 Lokatsiyani yuboring:",reply_markup=lok_kb())
    return UY_IJ_LOK

async def uy_ij_lok(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.message.location:
        loc=update.message.location
        context.user_data["lok"]={"lat":loc.latitude,"lon":loc.longitude}
    else: context.user_data["lok"]=None
    await update.message.reply_text(
        "📞 *10-qadam:* Kontakt\n\nTelefon yoki @username:",
        reply_markup=ReplyKeyboardRemove(),parse_mode="Markdown")
    return UY_IJ_KONTAKT

async def uy_ij_kontakt(update:Update,context:ContextTypes.DEFAULT_TYPE):
    elon=elon_saqlash(update.effective_user,context,{
        "tur":"uy_ijara",
        "mulk_tur":context.user_data.get("mulk_tur",""),
        "xona":context.user_data.get("xona",""),
        "paket":context.user_data.get("paket",""),
        "paket_nom":context.user_data.get("paket_nom",""),
        "narx":context.user_data.get("narx",""),
        "kontakt":update.message.text,
    })
    await update.message.reply_text(
        "✅ *Elon joylashtirildi!*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🆔 #"+str(elon["id"])+" | 🏠 Uy Ijara | "+elon["paket_nom"]+"\n"
        "📍 "+elon["tuman"]+" / "+elon["mahalla"]+"\n"
        "🏠 "+elon["mulk_tur"]+" | "+elon["xona"]+"\n"
        "💰 "+elon["narx"]+"\n"
        "📋 Sharoitlar:\n"+shart_txt(elon)+"\n"
        "📞 "+elon["kontakt"]+" | 📸 "+str(len(elon["media"]))+" ta"
        +lok_txt(elon)+"\n\n🔔 Ijarachilar siz bilan bog'lanadi!",
        parse_mode="Markdown")
    return await bosh_show(update,context)

# ═══════════════════════════════
#         UY/DOM SOTISH
# ═══════════════════════════════
async def uy_sot_start(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data.clear()
    context.user_data.update({"tur":"uy_sotish","media":[],"shartlar":[]})
    await q.edit_message_text(
        "💰 *Uy/Dom Sotish*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "📍 *1-qadam:* Tuman tanlang",
        reply_markup=tuman_kb("us_t_"),parse_mode="Markdown")
    return UY_SOT_TUMAN

async def uy_sot_tuman(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["tuman"]=q.data.replace("us_t_","")
    await q.edit_message_text(
        "💰 *Uy/Dom Sotish*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🏘 *2-qadam:* Mahalla tanlang\n\nTuman: *"+context.user_data["tuman"]+"*",
        reply_markup=mahalla_kb(context.user_data["tuman"],"us_m_"),parse_mode="Markdown")
    return UY_SOT_MAHALLA

async def uy_sot_mahalla(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["mahalla"]=q.data.replace("us_m_","")
    await q.edit_message_text(
        "🏠 *3-qadam:* Mulk turi tanlang",
        reply_markup=uy_tur_kb("us_tur_"),parse_mode="Markdown")
    return UY_SOT_TUR

async def uy_sot_tur(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    tur_map={"hovli":"🏡 Hovli","dom":"🏢 Dom/Kvartira","tijorat":"🏪 Tijorat","sanoat":"🏭 Sanoat"}
    context.user_data["mulk_tur"]=tur_map.get(q.data.replace("us_tur_",""),"")
    await q.edit_message_text(
        "🚪 *4-qadam:* Xona soni tanlang",
        reply_markup=xona_kb("us_x_"),parse_mode="Markdown")
    return UY_SOT_XONA

async def uy_sot_xona(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["xona"]=q.data.replace("us_x_","")+" xona"
    await q.edit_message_text(
        "💰 *5-qadam:* Umumiy Narx\n\n"
        "📍 "+context.user_data["tuman"]+" / "+context.user_data["mahalla"]+"\n"
        "🏠 "+context.user_data["mulk_tur"]+" | "+context.user_data["xona"]+"\n\n"
        "Umumiy sotish narxini kiriting:\n_(Masalan: 150 000 000 so'm yoki 15 000$)_",
        parse_mode="Markdown")
    return UY_SOT_NARX

async def uy_sot_narx(update:Update,context:ContextTypes.DEFAULT_TYPE):
    context.user_data["narx"]=update.message.text
    await update.message.reply_text(
        "📅 *6-qadam:* Necha yilga bo'lib to'lash?\n\n"
        "_(Masalan: 1 yil, 2 yil, 5 yil yoki Yo'q)_",
        parse_mode="Markdown")
    return UY_SOT_YILLIK

async def uy_sot_yillik(update:Update,context:ContextTypes.DEFAULT_TYPE):
    context.user_data["yillik"]=update.message.text
    await update.message.reply_text(
        "📊 *7-qadam:* Yillik foiz stavkasi?\n\n"
        "_(Masalan: 0%, 12%, 18% yoki Yo'q)_",
        parse_mode="Markdown")
    return UY_SOT_FOIZ

async def uy_sot_foiz(update:Update,context:ContextTypes.DEFAULT_TYPE):
    context.user_data["foiz"]=update.message.text
    # Oylik to'lovni hisoblash
    try:
        narx=float(''.join(c for c in context.user_data.get("narx","0") if c.isdigit()))
        yil_str=context.user_data.get("yillik","0")
        yil=float(''.join(c for c in yil_str if c.isdigit()) or "0")
        foiz=float(''.join(c for c in update.message.text if c.isdigit() or c=='.') or "0")
        if yil>0:
            oylik=narx/(yil*12)+(narx*foiz/100/12)
            context.user_data["oylik"]=f"{round(oylik):,} so'm/oy".replace(","," ")
        else: context.user_data["oylik"]="Yo'q"
    except: context.user_data["oylik"]="—"

    context.user_data["shartlar"]=[]
    await update.message.reply_text(
        "💳 *Hisoblangan oylik to'lov:* "+context.user_data["oylik"]+"\n\n"
        "📋 *8-qadam:* Sharoitlar\n\nKerakli sharoitlarni tanlang:",
        reply_markup=shart_kb([]),parse_mode="Markdown")
    return UY_SOT_SHART

async def uy_sot_shart(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    if q.data=="sh_done":
        await q.edit_message_text(
            "📸 *9-qadam:* Rasm/Video\n\nUy rasmlari yuboring _(5 tagacha)_:",
            reply_markup=media_kb(),parse_mode="Markdown")
        return UY_SOT_MEDIA
    idx=int(q.data.replace("sh_",""))
    sh=SHARTLAR_LIST[idx]
    shartlar=context.user_data.get("shartlar",[])
    if sh in shartlar: shartlar.remove(sh)
    else: shartlar.append(sh)
    context.user_data["shartlar"]=shartlar
    await q.edit_message_text(
        "📋 *8-qadam:* Sharoitlar\n\nTanlangan: "+str(len(shartlar))+" ta\n\nYana tanlang yoki ✅ Tayyor bosing:",
        reply_markup=shart_kb(shartlar),parse_mode="Markdown")
    return UY_SOT_SHART

async def uy_sot_media(update:Update,context:ContextTypes.DEFAULT_TYPE):
    return await media_qabul(update,context,UY_SOT_MEDIA)

async def uy_sot_media_done(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    await q.edit_message_text("🗺 *10-qadam:* Lokatsiya",parse_mode="Markdown")
    await update.effective_message.reply_text("📍 Lokatsiyani yuboring:",reply_markup=lok_kb())
    return UY_SOT_LOK

async def uy_sot_lok(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.message.location:
        loc=update.message.location
        context.user_data["lok"]={"lat":loc.latitude,"lon":loc.longitude}
    else: context.user_data["lok"]=None
    await update.message.reply_text(
        "📞 *11-qadam:* Kontakt\n\nTelefon yoki @username:",
        reply_markup=ReplyKeyboardRemove(),parse_mode="Markdown")
    return UY_SOT_KONTAKT

async def uy_sot_kontakt(update:Update,context:ContextTypes.DEFAULT_TYPE):
    elon=elon_saqlash(update.effective_user,context,{
        "tur":"uy_sotish",
        "mulk_tur":context.user_data.get("mulk_tur",""),
        "xona":context.user_data.get("xona",""),
        "narx":context.user_data.get("narx",""),
        "yillik":context.user_data.get("yillik","—"),
        "foiz":context.user_data.get("foiz","—"),
        "oylik":context.user_data.get("oylik","—"),
        "kontakt":update.message.text,
    })
    await update.message.reply_text(
        "✅ *Elon joylashtirildi!*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🆔 #"+str(elon["id"])+" | 💰 Uy Sotish\n"
        "📍 "+elon["tuman"]+" / "+elon["mahalla"]+"\n"
        "🏠 "+elon["mulk_tur"]+" | "+elon["xona"]+"\n"
        "💰 Narx: "+elon["narx"]+"\n"
        "📅 Bo'lib to'lash: "+elon["yillik"]+"\n"
        "📊 Foiz: "+elon["foiz"]+"\n"
        "💳 Oylik to'lov: "+elon["oylik"]+"\n"
        "📋 Sharoitlar:\n"+shart_txt(elon)+"\n"
        "📞 "+elon["kontakt"]+" | 📸 "+str(len(elon["media"]))+" ta"
        +lok_txt(elon)+"\n\n🔔 Xaridorlar siz bilan bog'lanadi!",
        parse_mode="Markdown")
    return await bosh_show(update,context)

# ═══════════════════════════════
#         kVt SOTISH
# ═══════════════════════════════
async def kvt_sot_start(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data.clear()
    context.user_data.update({"tur":"kvt_sotish","media":[],"shartlar":[]})
    await q.edit_message_text(
        "⚡ *kVt Sotish*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "📍 *1-qadam:* Tuman tanlang",
        reply_markup=tuman_kb("ks_t_"),parse_mode="Markdown")
    return KVT_SOT_TUMAN

async def kvt_sot_tuman(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["tuman"]=q.data.replace("ks_t_","")
    await q.edit_message_text(
        "⚡ *kVt Sotish*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🏘 *2-qadam:* Mahalla tanlang\n\nTuman: *"+context.user_data["tuman"]+"*",
        reply_markup=mahalla_kb(context.user_data["tuman"],"ks_m_"),parse_mode="Markdown")
    return KVT_SOT_MAHALLA

async def kvt_sot_mahalla(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["mahalla"]=q.data.replace("ks_m_","")
    await q.edit_message_text(
        "⚡ *3-qadam:* kVt Miqdori\n\n"
        "📍 "+context.user_data["tuman"]+" / "+context.user_data["mahalla"]+"\n\n"
        "Necha kVt sotasiz?\n_(Masalan: 5, 10, 15, 20)_",
        parse_mode="Markdown")
    return KVT_SOT_MIQDOR

async def kvt_sot_miqdor(update:Update,context:ContextTypes.DEFAULT_TYPE):
    context.user_data["miqdor"]=update.message.text
    await update.message.reply_text(
        "💰 *4-qadam:* Narx\n\nNarxini kiriting:\n_(Masalan: 800 so'm/kVt)_",
        parse_mode="Markdown")
    return KVT_SOT_NARX

async def kvt_sot_narx(update:Update,context:ContextTypes.DEFAULT_TYPE):
    context.user_data["narx"]=update.message.text
    context.user_data["shartlar"]=[]
    await update.message.reply_text(
        "📋 *5-qadam:* Sharoitlar\n\nKerakli sharoitlarni tanlang:",
        reply_markup=shart_kb([]),parse_mode="Markdown")
    return KVT_SOT_SHART

async def kvt_sot_shart(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    if q.data=="sh_done":
        await q.edit_message_text(
            "📸 *6-qadam:* Rasm/Video\n\nRasm yoki video yuboring _(5 tagacha)_:",
            reply_markup=media_kb(),parse_mode="Markdown")
        return KVT_SOT_MEDIA
    idx=int(q.data.replace("sh_",""))
    sh=SHARTLAR_LIST[idx]
    shartlar=context.user_data.get("shartlar",[])
    if sh in shartlar: shartlar.remove(sh)
    else: shartlar.append(sh)
    context.user_data["shartlar"]=shartlar
    await q.edit_message_text(
        "📋 *5-qadam:* Sharoitlar\n\nTanlangan: "+str(len(shartlar))+" ta\n\nYana tanlang yoki ✅ Tayyor bosing:",
        reply_markup=shart_kb(shartlar),parse_mode="Markdown")
    return KVT_SOT_SHART

async def kvt_sot_media(update:Update,context:ContextTypes.DEFAULT_TYPE):
    return await media_qabul(update,context,KVT_SOT_MEDIA)

async def kvt_sot_media_done(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    await q.edit_message_text("🗺 *7-qadam:* Lokatsiya",parse_mode="Markdown")
    await update.effective_message.reply_text("📍",reply_markup=lok_kb())
    return KVT_SOT_LOK

async def kvt_sot_lok(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.message.location:
        loc=update.message.location
        context.user_data["lok"]={"lat":loc.latitude,"lon":loc.longitude}
    else: context.user_data["lok"]=None
    await update.message.reply_text(
        "📞 *8-qadam:* Kontakt\n\nTelefon yoki @username:",
        reply_markup=ReplyKeyboardRemove(),parse_mode="Markdown")
    return KVT_SOT_KONTAKT

async def kvt_sot_kontakt(update:Update,context:ContextTypes.DEFAULT_TYPE):
    elon=elon_saqlash(update.effective_user,context,{
        "tur":"kvt_sotish",
        "miqdor":context.user_data.get("miqdor",""),
        "narx":context.user_data.get("narx",""),
        "kontakt":update.message.text,
    })
    await update.message.reply_text(
        "✅ *Elon joylashtirildi!*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "🆔 #"+str(elon["id"])+" | ⚡ kVt Sotish\n"
        "📍 "+elon["tuman"]+" / "+elon["mahalla"]+"\n"
        "⚡ "+elon["miqdor"]+" kVt | 💰 "+elon["narx"]+"\n"
        "📋 Sharoitlar:\n"+shart_txt(elon)+"\n"
        "📞 "+elon["kontakt"]+" | 📸 "+str(len(elon["media"]))+" ta"
        +lok_txt(elon)+"\n\n🔔 Xaridorlar siz bilan bog'lanadi!",
        parse_mode="Markdown")
    return await bosh_show(update,context)

# ═══════════════════════════════
#           QIDIRISH
# ═══════════════════════════════
async def qid_start(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    kb=InlineKeyboardMarkup([
        [InlineKeyboardButton("⚡ kVt Ijara (Soatlik)",callback_data="qt_kvt_ij_soatlik")],
        [InlineKeyboardButton("⚡ kVt Ijara (Kunlik)",callback_data="qt_kvt_ij_kunlik")],
        [InlineKeyboardButton("⚡ kVt Ijara (Oylik)",callback_data="qt_kvt_ij_oylik")],
        [InlineKeyboardButton("⚡ kVt Sotish",callback_data="qt_kvt_sotish")],
        [InlineKeyboardButton("🏠 Uy/Dom Ijara",callback_data="qt_uy_ijara")],
        [InlineKeyboardButton("💰 Uy/Dom Sotish",callback_data="qt_uy_sotish")],
        [InlineKeyboardButton("🔍 Hammasi",callback_data="qt_hammasi")],
        [InlineKeyboardButton("🔙 Orqaga",callback_data="bosh")],
    ])
    await q.edit_message_text(
        "🔍 *Qidirish*\n━━━━━━━━━━━━━━━━━━━━━━\n\nQanday elon qidiryapsiz?",
        reply_markup=kb,parse_mode="Markdown")
    return QID_TUR

async def qid_tur(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["q_tur"]=q.data.replace("qt_","")
    await q.edit_message_text(
        "📍 *Tuman tanlang*\n━━━━━━━━━━━━━━━━━━━━━━",
        reply_markup=tuman_kb("qq_t_"),parse_mode="Markdown")
    return QID_TUMAN

async def qid_tuman(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    tuman=q.data.replace("qq_t_","")
    context.user_data["q_tuman"]=tuman
    kb=mahalla_kb(tuman,"qq_m_")
    kb.inline_keyboard.insert(0,[InlineKeyboardButton("🔍 "+tuman+" — Hammasi",callback_data="qq_m_ALL")])
    await q.edit_message_text(
        "🏘 *Mahalla tanlang*\n\nTuman: *"+tuman+"*",
        reply_markup=kb,parse_mode="Markdown")
    return QID_MAHALLA

async def qid_mahalla(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    mahalla=q.data.replace("qq_m_","")
    tuman=context.user_data.get("q_tuman","")
    tur=context.user_data.get("q_tur","hammasi")
    db=db_load()
    res=[]
    for e in db["elonlar"]:
        if not e["faol"] or e["tuman"]!=tuman: continue
        if mahalla!="ALL" and e["mahalla"]!=mahalla: continue
        if tur=="hammasi": res.append(e)
        elif tur=="kvt_ij_soatlik" and e["tur"]=="kvt_ijara" and e.get("paket")=="soatlik": res.append(e)
        elif tur=="kvt_ij_kunlik" and e["tur"]=="kvt_ijara" and e.get("paket")=="kunlik": res.append(e)
        elif tur=="kvt_ij_oylik" and e["tur"]=="kvt_ijara" and e.get("paket")=="oylik": res.append(e)
        elif tur=="kvt_sotish" and e["tur"]=="kvt_sotish": res.append(e)
        elif tur=="uy_ijara" and e["tur"]=="uy_ijara": res.append(e)
        elif tur=="uy_sotish" and e["tur"]=="uy_sotish": res.append(e)

    if not res:
        await q.edit_message_text(
            "😔 *Elon topilmadi*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "Bu hududda hozircha elon yo'q.\nSiz ham elon bering!",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📢 Elon berish",callback_data="e_kvt_ij"),
                InlineKeyboardButton("🔙 Menyu",callback_data="bosh"),
            ]]),parse_mode="Markdown")
        return BOSH

    hudud=tuman+(" / "+mahalla if mahalla!="ALL" else " (Barchasi)")
    await q.edit_message_text("✅ *"+str(len(res))+" ta elon topildi!*\n📍 "+hudud,parse_mode="Markdown")

    tur_nomlar={"kvt_ijara":"⚡ kVt Ijara","kvt_sotish":"⚡ kVt Sotish","uy_ijara":"🏠 Uy Ijara","uy_sotish":"💰 Uy Sotish"}

    for e in res[:10]:
        b=e.get("baholar",[]); avg=round(sum(b)/len(b),1) if b else 0
        yulduz="⭐"*round(avg) if avg else "☆"
        sh="\n".join(e.get("shartlar",[])) if e.get("shartlar") else "—"
        lt=lok_txt(e).replace("[Xaritada ko'rish]","<a href='https://maps.google.com/?q="+str(e.get("lok",{}).get("lat",""))+"," +str(e.get("lok",{}).get("lon",""))+"'>Xaritada ko'rish</a>") if e.get("lok") else ""
        lt="\n🗺 <a href='https://maps.google.com/?q="+str(e.get("lok",{}).get("lat","0"))+","+str(e.get("lok",{}).get("lon","0"))+"'>Xaritada ko'rish</a>" if e.get("lok") else ""

        tur_nom=tur_nomlar.get(e["tur"],"")
        paket_nom=e.get("paket_nom","")

        if e["tur"] in ["kvt_ijara","kvt_sotish"]:
            txt=("<b>"+tur_nom+("|"+paket_nom if paket_nom else "")+"</b>\n"
                 "━━━━━━━━━━━━━━━━━━━━━━\n"
                 "🆔 #"+str(e["id"])+" | 📍 "+e["tuman"]+" / "+e["mahalla"]+"\n"
                 "⚡ "+e.get("miqdor","")+" kVt | 💰 "+e.get("narx","")+"\n"
                 "📋 Sharoitlar:\n"+sh+"\n"
                 "📞 "+e.get("kontakt","")+" | ⭐ "+yulduz+" ("+str(avg)+"/5)\n📅 "+e["sana"]+lt)
        else:
            txt=("<b>"+tur_nom+("|"+paket_nom if paket_nom else "")+"</b>\n"
                 "━━━━━━━━━━━━━━━━━━━━━━\n"
                 "🆔 #"+str(e["id"])+" | 📍 "+e["tuman"]+" / "+e["mahalla"]+"\n"
                 "🏠 "+e.get("mulk_tur","")+" | "+e.get("xona","")+"\n"
                 "💰 "+e.get("narx","")+"\n")
            if e["tur"]=="uy_sotish":
                txt+=("📅 Bo'lib to'lash: "+e.get("yillik","—")+"\n"
                      "📊 Foiz: "+e.get("foiz","—")+"\n"
                      "💳 Oylik: "+e.get("oylik","—")+"\n")
            txt+=("📋 Sharoitlar:\n"+sh+"\n"
                  "📞 "+e.get("kontakt","")+" | ⭐ "+yulduz+" ("+str(avg)+"/5)\n📅 "+e["sana"]+lt)

        kb2=InlineKeyboardMarkup([[InlineKeyboardButton("⭐ Baho ber",callback_data="baho_"+str(e["id"]))]])
        media=e.get("media",[])
        try:
            if media:
                if media[0]["tur"]=="photo": await update.effective_message.reply_photo(media[0]["id"],caption=txt,reply_markup=kb2,parse_mode="HTML")
                else: await update.effective_message.reply_video(media[0]["id"],caption=txt,reply_markup=kb2,parse_mode="HTML")
            else: await update.effective_message.reply_text(txt,reply_markup=kb2,parse_mode="HTML")
        except: await update.effective_message.reply_text(txt,reply_markup=kb2,parse_mode="HTML")

    return await bosh_show(update,context)

# ═══════════════════════════════
#       MENING ELONLARIM
# ═══════════════════════════════
async def mening(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    db=db_load(); res=[e for e in db["elonlar"] if e["user_id"]==update.effective_user.id]
    if not res:
        await q.edit_message_text(
            "📄 *Mening Elonlarim*\n━━━━━━━━━━━━━━━━━━━━━━\n\nSizda hali elon yo'q!",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📢 Elon berish",callback_data="e_kvt_ij")]]),
            parse_mode="Markdown")
        return BOSH
    txt="📄 *Mening Elonlarim* ("+str(len(res))+" ta)\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    tur_nomlar={"kvt_ijara":"⚡kVt Ijara","kvt_sotish":"⚡kVt Sotish","uy_ijara":"🏠Uy Ijara","uy_sotish":"💰Uy Sotish"}
    for e in res:
        holat="✅" if e["faol"] else "❌"
        txt+=holat+" #"+str(e["id"])+" | "+tur_nomlar.get(e["tur"],e["tur"])+"\n"
        txt+="📍 "+e["tuman"]+"/"+e["mahalla"]+" | 💰 "+e.get("narx","—")+"\n📅 "+e["sana"]+"\n\n"
    await q.edit_message_text(txt,parse_mode="Markdown")
    return await bosh_show(update,context)

# ═══════════════════════════════
#            TOP
# ═══════════════════════════════
async def top(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    db=db_load(); stat={}
    for e in db["elonlar"]:
        if e.get("baholar"):
            uid=e["user_id"]
            if uid not in stat: stat[uid]={"kontakt":e.get("kontakt",""),"b":[]}
            stat[uid]["b"].extend(e["baholar"])
    if not stat:
        await q.edit_message_text("🏆 *Top*\n━━━━━━━━━━━━━━━━━━━━━━\n\nHali reyting yo'q!",parse_mode="Markdown")
        return await bosh_show(update,context)
    top5=sorted(stat.items(),key=lambda x:sum(x[1]["b"])/len(x[1]["b"]),reverse=True)[:5]
    medals=["🥇","🥈","🥉","4️⃣","5️⃣"]
    txt="🏆 *Top 5*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    for i,(_, info) in enumerate(top5):
        avg=sum(info["b"])/len(info["b"])
        txt+=medals[i]+" "+info["kontakt"]+" — ⭐ "+str(round(avg,1))+"/5\n"
    await q.edit_message_text(txt,parse_mode="Markdown")
    return await bosh_show(update,context)

# ═══════════════════════════════
#            BAHO
# ═══════════════════════════════
async def baho_s(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    context.user_data["baho_id"]=int(q.data.split("_")[1])
    kb=InlineKeyboardMarkup([[
        InlineKeyboardButton("1⭐",callback_data="bl_1"),
        InlineKeyboardButton("2⭐",callback_data="bl_2"),
        InlineKeyboardButton("3⭐",callback_data="bl_3"),
        InlineKeyboardButton("4⭐",callback_data="bl_4"),
        InlineKeyboardButton("5⭐",callback_data="bl_5"),
    ]])
    await q.edit_message_text("⭐ *Bahoni tanlang:*",reply_markup=kb,parse_mode="Markdown")
    return BAHO

async def baho_save(update:Update,context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    ball=int(q.data.split("_")[1]); eid=context.user_data.get("baho_id")
    db=db_load()
    for e in db["elonlar"]:
        if e["id"]==eid: e["baholar"].append(ball); break
    db_save(db)
    await q.edit_message_text("✅ *Rahmat! Bahoyingiz saqlandi!*",parse_mode="Markdown")
    return await bosh_show(update,context)

# ═══════════════════════════════
#          ADMIN PANEL
# ═══════════════════════════════
async def admin(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("⛔ Ruxsat yo'q."); return
    db=db_load()
    await update.message.reply_text(
        "🔧 *ADMIN PANEL*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "📊 Statistika:\n"
        "• Jami elonlar: "+str(len(db["elonlar"]))+"\n"
        "• Faol: "+str(len([e for e in db["elonlar"] if e["faol"]]))+"\n"
        "• Foydalanuvchilar: "+str(len(db["users"]))+"\n"
        "• Bloklangan: "+str(len(db["bloklangan"]))+"\n\n"
        "📋 Buyruqlar:\n"
        "/oelon `[id]` — O'chirish\n"
        "/bloklash `[id]` — Bloklash\n"
        "/razblok `[id]` — Blokni ochish\n"
        "/reklama `[matn]` — Xabar yuborish\n"
        "/stat — Statistika\n"
        "/elonlar — Oxirgi elonlar",
        parse_mode="Markdown")

async def adm_stat(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS: return
    db=db_load()
    turlar={}
    for e in db["elonlar"]:
        t=e["tur"]; turlar[t]=turlar.get(t,0)+1
    bugun=datetime.now().strftime("%d.%m.%Y")
    bg=len([e for e in db["elonlar"] if e["sana"].startswith(bugun)])
    txt="📊 *Statistika*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    tur_nomlar={"kvt_ijara":"⚡ kVt Ijara","kvt_sotish":"⚡ kVt Sotish","uy_ijara":"🏠 Uy Ijara","uy_sotish":"💰 Uy Sotish"}
    for t,n in turlar.items():
        txt+="• "+tur_nomlar.get(t,t)+": "+str(n)+"\n"
    txt+="\n📅 Bugungi: "+str(bg)+"\n👥 Foydalanuvchilar: "+str(len(db["users"]))
    await update.message.reply_text(txt,parse_mode="Markdown")

async def adm_oelon(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS: return
    try:
        eid=int(context.args[0]); db=db_load()
        for e in db["elonlar"]:
            if e["id"]==eid: e["faol"]=False; db_save(db); await update.message.reply_text("✅ #"+str(eid)+" o'chirildi."); return
        await update.message.reply_text("❌ Topilmadi.")
    except: await update.message.reply_text("Ishlatish: /oelon [id]")

async def adm_bloklash(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS: return
    try:
        uid=int(context.args[0]); db=db_load()
        if uid not in db["bloklangan"]:
            db["bloklangan"].append(uid); db_save(db)
            await update.message.reply_text("✅ "+str(uid)+" bloklandi.")
        else: await update.message.reply_text("⚠️ Allaqachon bloklangan.")
    except: await update.message.reply_text("Ishlatish: /bloklash [user_id]")

async def adm_razblok(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS: return
    try:
        uid=int(context.args[0]); db=db_load()
        if uid in db["bloklangan"]:
            db["bloklangan"].remove(uid); db_save(db)
            await update.message.reply_text("✅ Blok ochildi.")
        else: await update.message.reply_text("⚠️ Bloklangan emas.")
    except: await update.message.reply_text("Ishlatish: /razblok [user_id]")

async def adm_reklama(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS: return
    if not context.args: await update.message.reply_text("Ishlatish: /reklama [matn]"); return
    matn=" ".join(context.args); db=db_load(); n=0
    for u in db["users"]:
        try:
            await context.bot.send_message(chat_id=u["id"],text="📢 *REKLAMA*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"+matn,parse_mode="Markdown")
            n+=1
        except: pass
    await update.message.reply_text("✅ "+str(n)+" ta foydalanuvchiga yuborildi.")

async def adm_elonlar(update:Update,context:ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS: return
    db=db_load(); el=db["elonlar"][-10:]
    if not el: await update.message.reply_text("Elonlar yo'q."); return
    txt="📋 *Oxirgi 10 ta elon:*\n━━━━━━━━━━━━━━━━━━━━━━\n\n"
    for e in el:
        txt+=("✅" if e["faol"] else "❌")+" #"+str(e["id"])+" | "+e["tur"]+" | "+e["tuman"]+"/"+e["mahalla"]+" | "+e.get("kontakt","—")+"\n"
    await update.message.reply_text(txt,parse_mode="Markdown")

async def bekor(update:Update,context:ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Bekor qilindi.",reply_markup=ReplyKeyboardRemove())
    return await bosh_show(update,context)

# ═══════════════════════════════
#             MAIN
# ═══════════════════════════════
def main():
    app=ApplicationBuilder().token(TOKEN).build()
    conv=ConversationHandler(
        entry_points=[CommandHandler("start",start)],
        states={
            BOSH:[
                CallbackQueryHandler(kvt_ij_start,pattern="^e_kvt_ij$"),
                CallbackQueryHandler(uy_ij_start,pattern="^e_uy_ij$"),
                CallbackQueryHandler(uy_sot_start,pattern="^e_uy_sot$"),
                CallbackQueryHandler(kvt_sot_start,pattern="^e_kvt_sot$"),
                CallbackQueryHandler(qid_start,pattern="^qid$"),
                CallbackQueryHandler(mening,pattern="^men$"),
                CallbackQueryHandler(top,pattern="^top$"),
                CallbackQueryHandler(bosh_cb,pattern="^bosh$"),
                CallbackQueryHandler(baho_s,pattern="^baho_"),
            ],
            # kVt Ijara
            KVT_IJ_TUMAN:[CallbackQueryHandler(kvt_ij_tuman,pattern="^ki_t_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            KVT_IJ_MAHALLA:[CallbackQueryHandler(kvt_ij_mahalla,pattern="^ki_m_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            KVT_IJ_PAKET:[CallbackQueryHandler(kvt_ij_paket,pattern="^ki_p_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            KVT_IJ_MIQDOR:[MessageHandler(filters.TEXT&~filters.COMMAND,kvt_ij_miqdor)],
            KVT_IJ_NARX:[MessageHandler(filters.TEXT&~filters.COMMAND,kvt_ij_narx)],
            KVT_IJ_SHART:[CallbackQueryHandler(kvt_ij_shart,pattern="^sh_")],
            KVT_IJ_MEDIA:[MessageHandler(filters.PHOTO|filters.VIDEO,kvt_ij_media),CallbackQueryHandler(kvt_ij_media_done,pattern="^md_done$")],
            KVT_IJ_LOK:[MessageHandler(filters.LOCATION|(filters.TEXT&~filters.COMMAND),kvt_ij_lok)],
            KVT_IJ_KONTAKT:[MessageHandler(filters.TEXT&~filters.COMMAND,kvt_ij_kontakt)],
            # Uy Ijara
            UY_IJ_TUMAN:[CallbackQueryHandler(uy_ij_tuman,pattern="^ui_t_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            UY_IJ_MAHALLA:[CallbackQueryHandler(uy_ij_mahalla,pattern="^ui_m_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            UY_IJ_TUR:[CallbackQueryHandler(uy_ij_tur,pattern="^ui_tur_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            UY_IJ_XONA:[CallbackQueryHandler(uy_ij_xona,pattern="^ui_x_")],
            UY_IJ_PAKET:[CallbackQueryHandler(uy_ij_paket,pattern="^ui_p_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            UY_IJ_NARX:[MessageHandler(filters.TEXT&~filters.COMMAND,uy_ij_narx)],
            UY_IJ_SHART:[CallbackQueryHandler(uy_ij_shart,pattern="^sh_")],
            UY_IJ_MEDIA:[MessageHandler(filters.PHOTO|filters.VIDEO,uy_ij_media),CallbackQueryHandler(uy_ij_media_done,pattern="^md_done$")],
            UY_IJ_LOK:[MessageHandler(filters.LOCATION|(filters.TEXT&~filters.COMMAND),uy_ij_lok)],
            UY_IJ_KONTAKT:[MessageHandler(filters.TEXT&~filters.COMMAND,uy_ij_kontakt)],
            # Uy Sotish
            UY_SOT_TUMAN:[CallbackQueryHandler(uy_sot_tuman,pattern="^us_t_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            UY_SOT_MAHALLA:[CallbackQueryHandler(uy_sot_mahalla,pattern="^us_m_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            UY_SOT_TUR:[CallbackQueryHandler(uy_sot_tur,pattern="^us_tur_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            UY_SOT_XONA:[CallbackQueryHandler(uy_sot_xona,pattern="^us_x_")],
            UY_SOT_NARX:[MessageHandler(filters.TEXT&~filters.COMMAND,uy_sot_narx)],
            UY_SOT_YILLIK:[MessageHandler(filters.TEXT&~filters.COMMAND,uy_sot_yillik)],
            UY_SOT_FOIZ:[MessageHandler(filters.TEXT&~filters.COMMAND,uy_sot_foiz)],
            UY_SOT_SHART:[CallbackQueryHandler(uy_sot_shart,pattern="^sh_")],
            UY_SOT_MEDIA:[MessageHandler(filters.PHOTO|filters.VIDEO,uy_sot_media),CallbackQueryHandler(uy_sot_media_done,pattern="^md_done$")],
            UY_SOT_LOK:[MessageHandler(filters.LOCATION|(filters.TEXT&~filters.COMMAND),uy_sot_lok)],
            UY_SOT_KONTAKT:[MessageHandler(filters.TEXT&~filters.COMMAND,uy_sot_kontakt)],
            # kVt Sotish
            KVT_SOT_TUMAN:[CallbackQueryHandler(kvt_sot_tuman,pattern="^ks_t_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            KVT_SOT_MAHALLA:[CallbackQueryHandler(kvt_sot_mahalla,pattern="^ks_m_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            KVT_SOT_MIQDOR:[MessageHandler(filters.TEXT&~filters.COMMAND,kvt_sot_miqdor)],
            KVT_SOT_NARX:[MessageHandler(filters.TEXT&~filters.COMMAND,kvt_sot_narx)],
            KVT_SOT_SHART:[CallbackQueryHandler(kvt_sot_shart,pattern="^sh_")],
            KVT_SOT_MEDIA:[MessageHandler(filters.PHOTO|filters.VIDEO,kvt_sot_media),CallbackQueryHandler(kvt_sot_media_done,pattern="^md_done$")],
            KVT_SOT_LOK:[MessageHandler(filters.LOCATION|(filters.TEXT&~filters.COMMAND),kvt_sot_lok)],
            KVT_SOT_KONTAKT:[MessageHandler(filters.TEXT&~filters.COMMAND,kvt_sot_kontakt)],
            # Qidirish
            QID_TUR:[CallbackQueryHandler(qid_tur,pattern="^qt_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            QID_TUMAN:[CallbackQueryHandler(qid_tuman,pattern="^qq_t_"),CallbackQueryHandler(bosh_cb,pattern="^bosh$")],
            QID_MAHALLA:[CallbackQueryHandler(qid_mahalla,pattern="^qq_m_")],
            # Baho
            BAHO:[CallbackQueryHandler(baho_save,pattern="^bl_")],
        },
        fallbacks=[CommandHandler("bekor",bekor),CommandHandler("start",start)],
    )
    app.add_handler(conv)
    app.add_handler(CommandHandler("admin",admin))
    app.add_handler(CommandHandler("stat",adm_stat))
    app.add_handler(CommandHandler("oelon",adm_oelon))
    app.add_handler(CommandHandler("bloklash",adm_bloklash))
    app.add_handler(CommandHandler("razblok",adm_razblok))
    app.add_handler(CommandHandler("reklama",adm_reklama))
    app.add_handler(CommandHandler("elonlar",adm_elonlar))
    print("✅ Surxandaryo Bozori Bot ishlamoqda! 24/7")
    app.run_polling()

if __name__=="__main__":
    main()
