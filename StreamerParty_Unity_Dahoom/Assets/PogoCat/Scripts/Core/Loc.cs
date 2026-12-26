using System.Collections.Generic;
using System.Text;

namespace PogoCat
{
    /// <summary>English / Arabic strings plus the letter joining and right-to-left ordering Arabic needs.</summary>
    public static class Loc
    {
        public static bool Ar => SaveData.I.language == "ar";
        static readonly Dictionary<string, string[]> t = new Dictionary<string, string[]>
        {
            ["title1"] = new[] { "Streamer", "ستريمر" }, ["title2"] = new[] { "Party", "بارتي" },
            ["updates"] = new[] { "Updates", "التحديثات" }, ["u_new"] = new[] { "New update!", "تحديث جديد!" }, ["u_yours"] = new[] { "Your version: {0}", "نسختك: {0}" }, ["u_theirs"] = new[] { "New version: {0}", "النسخة الجديدة: {0}" },
            ["u_checking"] = new[] { "Looking for updates...", "قاعدين نشيّك على التحديثات..." }, ["u_latest"] = new[] { "You have the newest version!", "عندك آخر نسخة، كل شي تمام!" }, ["u_available"] = new[] { "A new version is ready for you", "في نسخة جديدة جاهزة لك" },
            ["u_downloading"] = new[] { "Downloading... {0}%", "قاعد ينزّل التحديث... {0}%" }, ["u_unpacking"] = new[] { "Checking the files...", "قاعدين نتأكد من الملفات..." }, ["u_ready"] = new[] { "The game closes for a moment and opens again by itself", "اللعبة بتسكّر شوي وترجع تفتح بروحها" },
            ["u_offline"] = new[] { "Could not reach the update page. Check your internet", "ما قدرنا نوصل لصفحة التحديث. شيّك على النت" }, ["u_faildown"] = new[] { "The download stopped. Try again", "التنزيل وقف. جرّب مرة ثانية" }, ["u_damaged"] = new[] { "The file arrived damaged. Try again", "الملف وصل خربان. جرّب مرة ثانية" },
            ["u_folder"] = new[] { "Windows does not let the game change this folder.\nGet the new version from the download page", "Windows ما يسمح نغيّر بهالمجلد.\nنزّل النسخة الجديدة من صفحة التحميل" }, ["u_space"] = new[] { "Not enough space on this drive. Free {0} MB and try again", "ما في مساحة كافية بالقرص. فضّ {0} ميجا وجرّب مرة ثانية" }, ["u_install"] = new[] { "The update did not start. Get it from the download page", "التحديث ما اشتغل. نزّله من صفحة التحميل" },
            ["u_done"] = new[] { "Updated! You are on version {0}", "تم التحديث! صرت على نسخة {0}" }, ["u_undone"] = new[] { "The update did not go in, your version is back as it was", "التحديث ما ضبط ورجّعنا نسختك مثل ما كانت" },
            ["u_none"] = new[] { "No update has come out yet", "ما نزل أي تحديث للحين" }, ["u_none2"] = new[] { "You have the newest version. When a new one comes out you will see it here", "عندك آخر نسخة. أول ما ينزل تحديث بيطلع لك هني" }, ["u_server"] = new[] { "The update page is not answering. Try again in a bit", "صفحة التحديث ما ترد الحين. جرّب بعد شوي" },
            ["b_open"] = new[] { "Change keys and controller buttons", "غيّر أزرار اليد والكيبورد" }, ["b_title"] = new[] { "Buttons", "تغيير الأزرار" }, ["b_general"] = new[] { "Both games", "عام" }, ["b_key"] = new[] { "Keyboard and mouse", "الكيبورد والماوس" }, ["b_default"] = new[] { "Back to the original", "رجّع الأزرار الأصلية" }, ["b_defaulted"] = new[] { "The original buttons are back", "رجعت الأزرار الأصلية" },
            ["b_rumble"] = new[] { "Controller vibration", "اهتزاز اليد" }, ["b_dead"] = new[] { "Stick dead zone (raise it if the stick drifts)", "المنطقة الميتة للعصا (زيدها إذا العصا تتحرك بروحها)" }, ["b_signs"] = new[] { "Button pictures", "شكل الأزرار على الشاشة" }, ["b_auto"] = new[] { "Automatic", "تلقائي" }, ["b_menukeys"] = new[] { "In the menus the sticks, the arrows and the two main buttons always work", "بالقوائم العصا والأسهم وزر الاختيار والرجوع يشتغلون دايم" },
            ["b_ask_key"] = new[] { "Press the new key", "اضغط الزر اليديد بالكيبورد أو الماوس" }, ["b_ask_pad"] = new[] { "Press the new button on the controller", "اضغط الزر اليديد باليد" }, ["b_cancel"] = new[] { "Cancel", "إلغاء" }, ["b_remove"] = new[] { "Remove", "شيل الزر" }, ["b_last"] = new[] { "Every action needs at least one button", "لازم يبقى زر واحد على الأقل" }, ["b_traded"] = new[] { "Traded places with: {0}", "تبدّل المكان مع: {0}" }, ["b_taken"] = new[] { "That is the only button for: {0}", "هذا الزر الوحيد لـ: {0}" },
            ["a_fwd"] = new[] { "Lean forward", "ميّل جدّام" }, ["a_back"] = new[] { "Lean back", "ميّل ورا" }, ["a_left"] = new[] { "Lean left", "ميّل يسار" }, ["a_right"] = new[] { "Lean right", "ميّل يمين" }, ["a_jump"] = new[] { "Big jump", "نطة عالية" }, ["a_brake"] = new[] { "Small soft hops", "نطات خفيفة" }, ["a_gas"] = new[] { "Gas", "بنزين" }, ["a_slow"] = new[] { "Brake and reverse", "بريك وريوس" }, ["a_kleft"] = new[] { "Steer left", "لف يسار" }, ["a_kright"] = new[] { "Steer right", "لف يمين" }, ["a_drift"] = new[] { "Hop and drift", "قفزة ودرفت" }, ["a_item"] = new[] { "Use item", "استخدام الأداة" }, ["a_behind"] = new[] { "Look behind", "تشوف وراك" }, ["a_reset"] = new[] { "Back to checkpoint or road", "رجوع لنقطة الحفظ أو الطريق" }, ["a_pause"] = new[] { "Pause", "وقفة" },
            ["pad_ps5"] = new[] { "PS5 controller", "يد PS5" }, ["pad_ps4"] = new[] { "PS4 controller", "يد PS4" }, ["pad_ps3"] = new[] { "PS3 controller", "يد PS3" }, ["pad_xbox"] = new[] { "Xbox controller", "يد إكس بوكس" }, ["pad_switch"] = new[] { "Switch controller", "يد سويتش" }, ["pad_any"] = new[] { "Controller", "يد تحكم" }, ["pad_none"] = new[] { "No controller connected", "ما في يد مشبوكة" }, ["pad_on"] = new[] { "Connected: {0}", "مشبوكة: {0}" }, ["pad_came"] = new[] { "{0} connected", "انشبكت {0}" }, ["pad_gone"] = new[] { "{0} disconnected", "انفصلت {0}" }, ["pad_first"] = new[] { "Connect a controller first", "شبّك يد التحكم أول" },
            ["u_go"] = new[] { "Update now", "حدّث الحين" }, ["u_check"] = new[] { "Check again", "شيّك مرة ثانية" }, ["u_again"] = new[] { "Try again", "جرّب مرة ثانية" }, ["u_page"] = new[] { "Download page", "صفحة التحميل" }, ["u_whatsnew"] = new[] { "What's new", "شنو الجديد" }, ["u_size"] = new[] { "{0} MB", "{0} ميجا" }, ["u_safe"] = new[] { "Your progress and records stay as they are", "تقدمك وأرقامك يبقون مثل ما هم" },
            ["play"] = new[] { "Play", "العب" }, ["continue"] = new[] { "Continue", "كمّل" }, ["levels"] = new[] { "Levels", "المراحل" }, ["settings"] = new[] { "Settings", "الإعدادات" }, ["controls"] = new[] { "Controls", "طريقة اللعب" }, ["quit"] = new[] { "Quit", "اطلع" }, ["back"] = new[] { "Back", "رجوع" }, ["lang"] = new[] { "العربية", "English" },
            ["karts"] = new[] { "Kart Race", "سباق السيارات" },
            ["kd_title"] = new[] { "Choose Your Driver", "اختر السايق" },
            ["kd_go"] = new[] { "Choose track", "الحلبات" },
            ["kt_title"] = new[] { "Choose a Track", "اختر الحلبة" },
            ["npc_salem"] = new[] { "Salem", "سالم" },
            ["kd_cat"] = new[] { "Quick off the line", "ينطلق بسرعة" },
            ["kd_basbousa"] = new[] { "Loves tight corners", "ملكة اللفات" },
            ["kd_noni"] = new[] { "Smooth and precise", "نظيفة ودقيقة بكل شي" },
            ["kd_salem"] = new[] { "Highest top speed", "أعلى سرعة" },
            ["kd_dhari"] = new[] { "Big, steady, won't budge", "ثابت ومحد يزحزحه" },
            ["kd_omar"] = new[] { "Heavy hitter, big drifts", "ثقيل ودرفته قوي" },
            ["kd_dahoom"] = new[] { "Smiles as he passes you", "يضحك لك ويسبقك" },
            ["ks_speed"] = new[] { "Speed", "السرعة" },
            ["ks_accel"] = new[] { "Launch", "الانطلاق" },
            ["ks_turn"] = new[] { "Steering", "اللفّات" },
            ["kt1"] = new[] { "Meadow Loop", "حلبة المرج" },
            ["kt2"] = new[] { "Sunset Bridge", "جسر الغروب" },
            ["kt3"] = new[] { "Rainbow Night", "ليل قوس قزح" },
            ["kt_len"] = new[] { "{0} m · 3 laps", "{0} متر · 3 لفات" },
            ["kt_best"] = new[] { "Best", "أفضل وقت" },
            ["kdiff"] = new[] { "Rivals", "المنافسين" },
            ["kdiff0"] = new[] { "Easy", "سهل" },
            ["kdiff1"] = new[] { "Medium", "متوسط" },
            ["kdiff2"] = new[] { "Hard", "صعب" },
            ["pick"] = new[] { "Drive!", "يلا نسوق!" },
            ["pos1"] = new[] { "1st", "الأول" },
            ["pos2"] = new[] { "2nd", "الثاني" },
            ["pos3"] = new[] { "3rd", "الثالث" },
            ["pos4"] = new[] { "4th", "الرابع" },
            ["pos5"] = new[] { "5th", "الخامس" },
            ["pos6"] = new[] { "6th", "السادس" },
            ["pos7"] = new[] { "7th", "السابع" },
            ["klap"] = new[] { "Lap", "اللفة" },
            ["kgo"] = new[] { "GO!", "انطلق!" },
            ["kfinal"] = new[] { "Final lap!", "آخر لفة!" },
            ["kwrong"] = new[] { "Wrong way!", "عكس الاتجاه!" },
            ["kfinish"] = new[] { "Finish!", "وصلت!" },
            ["kstall"] = new[] { "Too early!", "استعجلت!" },
            ["krocket"] = new[] { "Rocket start!", "انطلاقة صاروخية!" },
            ["ktrick"] = new[] { "Trick!", "حركة حلوة!" },
            ["kwin"] = new[] { "You won the race!", "فزت بالسباق!" },
            ["kplace"] = new[] { "You came {0}", "طلعت {0}" },
            ["ktracks"] = new[] { "Tracks", "الحلبات" },
            ["kdriver"] = new[] { "Change driver", "غيّر السايق" },
            ["kagain"] = new[] { "Race again", "عيد السباق" },
            ["kbestlap"] = new[] { "Best lap", "أسرع لفة" },
            ["kreset"] = new[] { "Back on the road", "رجعني للطريق" },
            ["m_pogo"] = new[] { "Pogo Adventure", "مغامرة البوقو" },
            ["karts_sub"] = new[] { "7 tracks, 3 cups, 4 modes", "7 حلبات  ·  3 كؤوس  ·  4 مودات" },
            ["km_sub"] = new[] { "Pick how you want to play", "اختر شلون تبي تلعب" },
            ["km_cups"] = new[] { "Cups", "الكؤوس" },
            ["km_single"] = new[] { "Single races", "سباقات مفردة" },
            ["km_races"] = new[] { "{0} races, points count", "{0} سباقات بالنقاط" },
            ["cup_gulf"] = new[] { "Gulf Cup", "كأس الخليج" },
            ["cup_sky"] = new[] { "Sky Cup", "كأس السما" },
            ["cup_grand"] = new[] { "Grand Cup", "الكأس الكبير" },
            ["m_race"] = new[] { "Quick Race", "سباق سريع" },
            ["m_race_d"] = new[] { "Seven drivers, one winner.\nFirst over the line", "سبعة سواقين وفايز واحد.\nأول من يوصل الخط" },
            ["m_trial"] = new[] { "Time Trial", "ضد الوقت" },
            ["m_trial_d"] = new[] { "Alone on the track, chasing\nthe ghost of your best run", "بروحك بالحلبة، تطارد\nشبح أسرع سباق لك" },
            ["m_out"] = new[] { "Knockout", "الأخير يطلع" },
            ["m_out_d"] = new[] { "Every 20 seconds the last one\nflies off. Who stays?", "كل 20 ثانية يطلع الأخير.\nمنو يبقى للنهاية؟" },
            ["m_fish"] = new[] { "Golden Fish Hunt", "صيد السمك" },
            ["m_fish_d"] = new[] { "90 seconds. Collect fish,\nor bump rivals and take theirs", "90 ثانية تجمع سمك،\nأو تصدم غيرك وتاخذ منه" },
            ["kitems"] = new[] { "Items", "الأدوات" },
            ["kit0"] = new[] { "None", "بدون" },
            ["kit1"] = new[] { "Normal", "عادية" },
            ["kit2"] = new[] { "Crazy", "جنونية" },
            ["klaps"] = new[] { "Laps", "اللفات" },
            ["kd_start"] = new[] { "Start the cup", "ابدأ الكأس" },
            ["kt_gulf"] = new[] { "Gulf cities", "مدن الخليج" },
            ["kt_sky"] = new[] { "Up in the sky", "فوق السما" },
            ["kt4"] = new[] { "Kuwait", "الكويت" },
            ["kt5"] = new[] { "Doha", "الدوحة" },
            ["kt6"] = new[] { "Riyadh", "الرياض" },
            ["kt7"] = new[] { "Jeddah", "جدة" },
            ["kt1_d"] = new[] { "Soft hills and an easy road. Good for your first race", "تلال خضرا وطريق سهل، زينة حق أول سباق" },
            ["kt2_d"] = new[] { "Long bridge between the islands, mind the gap", "جسر طويل بين الجزر، وانتبه من الفتحة" },
            ["kt3_d"] = new[] { "A road of light in the night, with nothing at its edges", "طريق من نور بالليل، وبدون حواجز" },
            ["kt4_d"] = new[] { "Along the Gulf road, past the towers, and a jump over the sea", "على شارع الخليج، يم الأبراج، ونطة فوق البحر" },
            ["kt5_d"] = new[] { "Sunset on the Corniche, between the pearl and the towers", "غروب الكورنيش، بين اللؤلؤة والأبراج" },
            ["kt6_d"] = new[] { "Through the desert and the city, over a bridge that crosses the track", "بين الصحرا والمدينة، وجسر يعدي فوق الحلبة" },
            ["kt7_d"] = new[] { "Night on the Red Sea, tight bends and fireworks", "ليل البحر الأحمر، لفات ضيقة وألعاب نارية" },
            ["kt_length"] = new[] { "Length", "الطول" },
            ["kt_m"] = new[] { "{0} m", "{0} م" },
            ["kt_hard"] = new[] { "Difficulty", "الصعوبة" },
            ["kb_trial"] = new[] { "Best trial", "أسرع محاولة" },
            ["kb_fish"] = new[] { "Most fish", "أكثر سمك" },
            ["kb_out"] = new[] { "Best place", "أحسن مركز" },
            ["kb_diff"] = new[] { "Difference", "الفرق" },
            ["ki4"] = new[] { "Three dates", "ثلاث تمرات" },
            ["ki5"] = new[] { "Karak spill", "كرك مسكوب" },
            ["ki6"] = new[] { "Falcon", "الصقر" },
            ["ki7"] = new[] { "Fish magnet", "مغناطيس السمك" },
            ["ki8"] = new[] { "Big horn", "الهرن القوي" },
            ["ki9"] = new[] { "Dust storm", "غبار" },
            ["ki10"] = new[] { "Pogo jump", "نطة البوقو" },
            ["kx1"] = new[] { "One long, strong boost", "سرعة قوية وطويلة" },
            ["kx2"] = new[] { "Rolls after the next driver ahead", "تلحق اللي جدامك وتلفه" },
            ["kx3"] = new[] { "Panels around the car stop one hit", "ألواح تلف السيارة وتصد ضربة" },
            ["kx4"] = new[] { "Three short boosts, use them when you like", "ثلاث دفعات سرعة، كل وحدة بوقتها" },
            ["kx5"] = new[] { "Hot puddle behind you, whoever drives in spins", "بقعة حارة وراك، اللي يدخلها يلف" },
            ["kx6"] = new[] { "Flies to the leader and dives on them", "يطير حق الأول وينقض عليه" },
            ["kx7"] = new[] { "Pulls every fish near you", "يسحب كل سمكة يمك" },
            ["kx8"] = new[] { "Blows away everyone around you", "يدز كل اللي حولك" },
            ["kx9"] = new[] { "Sand in the eyes of everyone ahead", "رمل بعيون كل اللي جدامك" },
            ["kx10"] = new[] { "Jump high, land on a roof and flatten it", "تنط عالي، وإذا نزلت على سيارة تسطحها" },
            ["kmh"] = new[] { "km/h", "كم/س" },
            ["kleft_out"] = new[] { "Last one out in", "الأخير يطلع بعد" },
            ["kleft_time"] = new[] { "Time left", "باقي" },
            ["ghost_none"] = new[] { "First run, no ghost yet", "أول محاولة، ما في شبح" },
            ["ghost_saved"] = new[] { "This run is your ghost now", "هالسباق صار شبحك" },
            ["kf_ouch"] = new[] { "Ouch!", "آخ!" },
            ["kf_self"] = new[] { "Your own!", "من إيدك!" },
            ["kf_by"] = new[] { "From {0}!", "من {0}!" },
            ["kf_got"] = new[] { "Got {0}!", "صدت {0}!" },
            ["kf_out"] = new[] { "{0} is out", "{0} طلع" },
            ["kout_you"] = new[] { "You are out!", "طلعت من السباق!" },
            ["klast"] = new[] { "Last one standing!", "بقيت للنهاية!" },
            ["ktimeup"] = new[] { "Time is up!", "خلص الوقت!" },
            ["kstill"] = new[] { "still in", "للحين موجود" },
            ["ktrial_new"] = new[] { "New best run!", "رقم جديد!" },
            ["ktrial_done"] = new[] { "Trial finished", "خلصت المحاولة" },
            ["kmodes"] = new[] { "All modes", "كل المودات" },
            ["cup_table"] = new[] { "Standings", "الترتيب العام" },
            ["cup_after"] = new[] { "After race {0} of {1}", "بعد السباق {0} من {1}" },
            ["cup_next"] = new[] { "Next race", "السباق الجاي" },
            ["cup_go"] = new[] { "Next race", "السباق الجاي" },
            ["cup_quit"] = new[] { "Leave the cup", "اطلع من الكأس" },
            ["cup_again"] = new[] { "Play the cup again", "عيد الكأس" },
            ["cup_won"] = new[] { "The cup is yours!", "الكأس لك!" },
            ["cup_place"] = new[] { "You came {0}", "طلعت {0}" },
            ["h_pick"] = new[] { "Move", "تنقّل" },
            ["h_ok"] = new[] { "Choose", "اختيار" },
            ["h_change"] = new[] { "Change", "تغيير" },
            ["k_arrows"] = new[] { "Arrows", "الأسهم" },
            ["s_lang"] = new[] { "Language", "اللغة" },
            ["kc_items"] = new[] { "Items", "الأدوات" },
            ["ki1"] = new[] { "Tuna turbo", "تيربو التونة" },
            ["ki2"] = new[] { "Yarn ball", "كرة الصوف" },
            ["ki3"] = new[] { "Shield", "الدرع" },
            ["kh_drive"] = new[] { "Hold to drive, and steer", "امسك البنزين عشان تمشي، ولف يمين ويسار" },
            ["kh_drift"] = new[] { "Hold while turning to drift. Blue sparks? Let go for a turbo!", "امسكه وانت تلف عشان تدرفت. صار الشرار أزرق؟ اتركه وياك تيربو!" },
            ["kh_item"] = new[] { "Use your item", "استخدم الأداة اللي معاك" },
            ["kc_title"] = new[] { "Kart controls", "تحكم السيارات" },
            ["kc_gas"] = new[] { "Gas and brake", "بنزين وبريك" },
            ["kc_steer"] = new[] { "Steer", "الدركسون" },
            ["kc_drift"] = new[] { "Hop and drift", "قفزة ودرفت" },
            ["kc_item"] = new[] { "Use item", "استخدام الأداة" },
            ["kc_back"] = new[] { "Look behind", "تشوف وراك" },
            ["kc_reset"] = new[] { "Back on the road", "ترجع للطريق" },
            ["kc_pogo"] = new[] { "Pogo", "البوقو" },
            ["kc_kart"] = new[] { "Karts", "السيارات" },
            ["kd_hint"] = new[] { "Pick with the mouse or arrows, then press Enter", "اختر بالماوس أو الأسهم، وبعدها Enter" },
            ["kd_hint_pad"] = new[] { "Pick with the stick, then press A", "اختر بالعصا، وبعدها A" },
            ["characters"] = new[] { "Character Selection", "اختيار الشخصية" }, ["char_cat"] = new[] { "Pogo Cat", "قطوة البوقو" }, ["char_cat_about"] = new[] { "The original sky hopper", "بطلة السما الأصلية" }, ["char_basbousa"] = new[] { "Basbousa", "بسبوسة" }, ["char_basbousa_about"] = new[] { "Cute, confident, always in style", "كيوت وواثقة وكشخة دايم" },
            ["char_noni"] = new[] { "Noni", "نوني" }, ["char_noni_about"] = new[] { "Confident, draws her own path", "واثقة وترسم طريجها بنفسها" }, ["choose"] = new[] { "Choose", "اختارها" }, ["chosen"] = new[] { "Selected", "مختارة" }, ["char_hint"] = new[] { "Drag to spin them around", "اسحب بالماوس عشان تلفهم" }, ["char_hint_pad"] = new[] { "Spin them with the right stick", "لفهم بالعصا اليمين" }, ["char_ok"] = new[] { "{0} is ready to bounce!", "{0} جاهزة للنط!" },
            ["npc_omar"] = new[] { "Omar", "عمر" },
            ["npc_dhari"] = new[] { "Dhari", "ضاري" },
            ["npc_dahoom"] = new[] { "Dahoom", "دحوم" },
            ["paused"] = new[] { "Paused", "وقفة" }, ["resume"] = new[] { "Resume", "كمّل اللعب" }, ["checkpoint_restart"] = new[] { "Last checkpoint", "آخر نقطة حفظ" }, ["restart"] = new[] { "Restart level", "أعد المرحلة" }, ["menu"] = new[] { "Main menu", "القائمة الرئيسية" },
            ["next"] = new[] { "Next level", "المرحلة الجاية" }, ["replay"] = new[] { "Play again", "العبها مرة ثانية" }, ["victory"] = new[] { "Purrfect landing!", "هبوط قطوي مثالي!" }, ["victory_all"] = new[] { "You rang every bell!", "دقّيت كل الأجراس!" },
            ["time"] = new[] { "Time", "الوقت" }, ["best"] = new[] { "Best", "أفضل وقت" }, ["newbest"] = new[] { "New best!", "رقم جديد!" }, ["fish"] = new[] { "Golden fish", "السمك الذهبي" }, ["falls"] = new[] { "Falls", "الطيحات" }, ["nextpaw"] = new[] { "Next paw under {0}", "البصمة الجاية تحت {0}" }, ["locked"] = new[] { "Finish the level before it", "خلّص اللي قبلها أول" }, ["notplayed"] = new[] { "Not played yet", "ما لعبتها للحين" },
            ["checkpoint"] = new[] { "Checkpoint!", "نقطة حفظ!" }, ["perfect"] = new[] { "Purrfect!", "نطّة مثالية!" }, ["fell"] = new[] { "Oops! Back to the flag", "أوبس! نرجع عند العلم" },
            ["s_audio"] = new[] { "Sound", "الصوت" }, ["s_master"] = new[] { "Overall volume", "الصوت العام" }, ["s_music"] = new[] { "Music", "الموسيقى" }, ["s_sfx"] = new[] { "Effects", "المؤثرات" },
            ["s_video"] = new[] { "Picture", "الصورة" }, ["s_quality"] = new[] { "Quality", "الجودة" }, ["q0"] = new[] { "Low", "منخفضة" }, ["q1"] = new[] { "Medium", "متوسطة" }, ["q2"] = new[] { "High", "عالية" }, ["s_full"] = new[] { "Full screen", "ملء الشاشة" }, ["s_vsync"] = new[] { "Vertical sync", "مزامنة الشاشة" }, ["s_fps"] = new[] { "Frame limit", "حد الإطارات" }, ["off"] = new[] { "Off", "لا" }, ["on"] = new[] { "On", "إي" }, ["nolimit"] = new[] { "None", "بدون حد" }, ["s_post"] = new[] { "Glow and colour effects", "توهج وتأثيرات الألوان" },
            ["s_game"] = new[] { "Gameplay", "اللعب" }, ["s_sens"] = new[] { "Camera speed", "سرعة الكاميرا" }, ["s_invert"] = new[] { "Invert camera up/down", "عكس الكاميرا فوق وتحت" }, ["s_auto"] = new[] { "Camera follows the path", "الكاميرا تلحق الطريق" }, ["s_guide"] = new[] { "Show landing ring", "حلقة مكان الهبوط" }, ["s_shake"] = new[] { "Camera shake", "اهتزاز الكاميرا" }, ["s_unlock"] = new[] { "Unlock all levels", "افتح كل المراحل" },
            ["c_move"] = new[] { "Lean and steer", "ميّل ووجّه" }, ["c_jump"] = new[] { "Hold for big jumps", "اضغط مطوّل لنطة عالية" }, ["c_perfect"] = new[] { "Tap on landing: purrfect bounce", "اضغط لحظة الهبوط: نطة مثالية" }, ["c_brake"] = new[] { "Hold for small soft hops", "اضغط مطوّل لنطات خفيفة" }, ["c_look"] = new[] { "Look around", "لف الكاميرا" }, ["c_restart"] = new[] { "Back to the checkpoint", "ارجع لنقطة الحفظ" }, ["c_pause"] = new[] { "Pause", "وقفة" }, ["k_mouse"] = new[] { "Mouse", "الماوس" }, ["k_lstick"] = new[] { "Left stick", "العصا اليسار" }, ["k_rstick"] = new[] { "Right stick", "العصا اليمين" }, ["k_space"] = new[] { "Space", "المسافة" }, ["c_key"] = new[] { "Keyboard", "الكيبورد" }, ["c_pad"] = new[] { "Controller", "يد التحكم" },
            ["t_move"] = new[] { "Lean where you want to go", "ميّل القطوة للجهة اللي تبيها" }, ["t_hop"] = new[] { "The pogo bounces by itself.\nLean before you land and it throws you that way", "البوقو ينط بروحه.\nميّل قبل لا تهبط وبيرميك بهالاتجاه" }, ["t_stop"] = new[] { "Let go and the cat slows down by itself", "فك الأزرار والقطوة تهدّي بروحها" }, ["t_jump"] = new[] { "Hold to push the spring: every bounce gets higher", "اضغط مطوّل وادفع النابض: كل نطة أعلى" }, ["t_brake"] = new[] { "Narrow bridge! Hold for small careful hops", "جسر ضيّق! اضغط مطوّل لنطات صغيرة" }, ["t_perfect"] = new[] { "Long jump ahead. Tap exactly as you land\nfor a purrfect bounce", "قدامك نطة طويلة. اضغط لحظة ما تهبط\nعشان نطة مثالية" }, ["t_ring"] = new[] { "The ring on the ground shows where you will land", "الحلقة على الأرض تبيّن لك وين بتهبط" }, ["t_goal"] = new[] { "Land on the pink cushion under the bell!", "انزل على المخدة الوردية تحت الجرس!" },
            ["h2"] = new[] { "Platforms on propellers move. Wait, then jump to where they will be", "المنصات اللي لها مراوح تتحرك.\nانطر، بعدين انقز لمكانها الجاي" }, ["h3"] = new[] { "White streaks are wind. Lean against it", "الخطوط البيضا هواء. ميّل عكسه" }, ["h4"] = new[] { "Ice has almost no grip. Lean gently and early", "الثلج ما يمسك. ميّل بهدوء وبدري" }, ["h5"] = new[] { "Everything you learned, under the stars", "كل اللي تعلمته، تحت النجوم" },
            ["confirm_restart"] = new[] { "Restart the level from the beginning?", "نعيد المرحلة من البداية؟" },
        };

        public static string Raw(string k) => t.TryGetValue(k, out var v) ? v[Ar ? 1 : 0] : k;
        public static string T(string k) => Fix(Raw(k));
        public static string F(string k, string arg) => Fix(Raw(k).Replace("{0}", arg));
        public static string LevelName(LevelDef d) => Fix(Ar ? d.nameAr : d.nameEn);

        // ---- shaping -------------------------------------------------------------------------------------------------
        const string Dual = "بتثجحخسشصضطظعغفقكلمنهيئ"; // join on both sides
        static readonly Dictionary<char, int> form = new Dictionary<char, int> {
            ['ء']=0xFE80,['آ']=0xFE81,['أ']=0xFE83,['ؤ']=0xFE85,['إ']=0xFE87,['ئ']=0xFE89,['ا']=0xFE8D,['ب']=0xFE8F,['ة']=0xFE93,['ت']=0xFE95,['ث']=0xFE99,['ج']=0xFE9D,['ح']=0xFEA1,['خ']=0xFEA5,['د']=0xFEA9,['ذ']=0xFEAB,['ر']=0xFEAD,['ز']=0xFEAF,['س']=0xFEB1,['ش']=0xFEB5,['ص']=0xFEB9,['ض']=0xFEBD,['ط']=0xFEC1,['ظ']=0xFEC5,['ع']=0xFEC9,['غ']=0xFECD,['ف']=0xFED1,['ق']=0xFED5,['ك']=0xFED9,['ل']=0xFEDD,['م']=0xFEE1,['ن']=0xFEE5,['ه']=0xFEE9,['و']=0xFEED,['ى']=0xFEEF,['ي']=0xFEF1 };
        static bool IsMark(char c) => c >= 0x64B && c <= 0x652;
        static bool HasArabic(string s) { foreach (char c in s) if (c >= 0x600 && c <= 0x6FF) return true; return false; }

        /// <summary>Joins the letters and returns the text in visual order, line by line, keeping numbers and Latin words readable.</summary>
        public static string Fix(string s)
        {
            if (string.IsNullOrEmpty(s) || !HasArabic(s)) return s; var lines = s.Split('\n'); for (int i = 0; i < lines.Length; i++) lines[i] = Line(lines[i]); return string.Join("\n", lines);
        }

        static string Line(string raw)
        {
            var sb = new StringBuilder(); foreach (char c in raw) if (!IsMark(c)) sb.Append(c); string s = sb.ToString(); var o = new List<char>();
            for (int i = 0; i < s.Length; i++)
            {
                char c = s[i]; if (!form.TryGetValue(c, out int f)) { o.Add(c); continue; }
                bool prev = i > 0 && Dual.IndexOf(s[i - 1]) >= 0 && c != 'ء';
                if (c == 'ل' && i + 1 < s.Length) { int la = s[i + 1] == 'آ' ? 0xFEF5 : s[i + 1] == 'أ' ? 0xFEF7 : s[i + 1] == 'إ' ? 0xFEF9 : s[i + 1] == 'ا' ? 0xFEFB : 0; if (la != 0) { o.Add((char)(la + (prev ? 1 : 0))); i++; continue; } }
                bool next = Dual.IndexOf(c) >= 0 && i + 1 < s.Length && form.ContainsKey(s[i + 1]) && s[i + 1] != 'ء';
                o.Add((char)(f + (prev && next ? 3 : next ? 2 : prev ? 1 : 0)));
            }
            o.Reverse(); var r = new StringBuilder(); int n = 0;
            while (n < o.Count)
            {
                char c = o[n];
                if (IsLtr(c)) { int e = n; while (e < o.Count && (IsLtr(o[e]) || (".:,/ ".IndexOf(o[e]) >= 0 && e + 1 < o.Count && IsLtr(o[e + 1])))) e++; for (int k = e - 1; k >= n; k--) r.Append(o[k]); n = e; continue; }
                r.Append(c == '(' ? ')' : c == ')' ? '(' : c); n++;
            }
            return r.ToString();
        }
        static bool IsLtr(char c) => (c >= '0' && c <= '9') || (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');

        public static string Clock(float s) { int m = (int)(s / 60); return $"{m}:{s - m * 60:00.00}"; }
    }
}
