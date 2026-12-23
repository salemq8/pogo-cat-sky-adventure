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
            ["title1"] = new[] { "Pogo Cat", "قطوة البوقو" }, ["title2"] = new[] { "Sky Adventure", "مغامرة السما" },
            ["play"] = new[] { "Play", "العب" }, ["continue"] = new[] { "Continue", "كمّل" }, ["levels"] = new[] { "Levels", "المراحل" }, ["settings"] = new[] { "Settings", "الإعدادات" }, ["controls"] = new[] { "Controls", "طريقة اللعب" }, ["quit"] = new[] { "Quit", "اطلع" }, ["back"] = new[] { "Back", "رجوع" }, ["lang"] = new[] { "العربية", "English" },
            ["karts"] = new[] { "Kart Race", "سباق السيارات" },
            ["kd_title"] = new[] { "Choose Your Driver", "اختر السايق" },
            ["kd_go"] = new[] { "Choose track", "اختر الحلبة" },
            ["kt_title"] = new[] { "Choose a Track", "اختر الحلبة" },
            ["npc_salem"] = new[] { "Salem", "سالم" },
            ["kd_cat"] = new[] { "Quick off the line", "ينطلق بسرعة" },
            ["kd_basbousa"] = new[] { "Loves tight corners", "ملكة اللفات" },
            ["kd_salem"] = new[] { "Highest top speed", "أعلى سرعة" },
            ["kd_omar"] = new[] { "Heavy hitter, big drifts", "ثقيل ودرفته قوي" },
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
            ["ki1"] = new[] { "Tuna turbo", "تيربو التونة" },
            ["ki2"] = new[] { "Yarn ball", "كرة الصوف" },
            ["ki3"] = new[] { "Bubble shield", "فقاعة الحماية" },
            ["kh_drive"] = new[] { "Steer with A and D, hold W to drive", "امسك W عشان تمشي، ولف بزر A وزر D" },
            ["kh_drift"] = new[] { "Hold while turning to drift. Sparks? Let go for a turbo!", "امسكه وانت تلف عشان تدرفت. طلع شرار؟ اتركه وياك تيربو!" },
            ["kh_item"] = new[] { "Use your item", "استخدم الأداة اللي معاك" },
            ["kc_title"] = new[] { "Kart controls", "تحكم السيارات" },
            ["kc_gas"] = new[] { "Gas and brake", "بنزين وبريك" },
            ["kc_steer"] = new[] { "Steer", "الدركسون" },
            ["kc_drift"] = new[] { "Hop and drift", "قفزة ودرفت" },
            ["kc_item"] = new[] { "Use item", "استخدام الأداة" },
            ["kc_back"] = new[] { "Look behind", "تشوف وراك" },
            ["kc_reset"] = new[] { "Back on the road", "ترجع للطريق" },
            ["kc_pogo"] = new[] { "Pogo controls", "تحكم البوقو" },
            ["kc_kart"] = new[] { "Kart controls", "تحكم السيارات" },
            ["kd_hint"] = new[] { "Pick with the mouse or arrows, then press Enter", "اختر بالماوس أو الأسهم، وبعدها Enter" },
            ["kd_hint_pad"] = new[] { "Pick with the stick, then press A", "اختر بالعصا، وبعدها A" },
            ["characters"] = new[] { "Character Selection", "اختيار الشخصية" }, ["char_cat"] = new[] { "Pogo Cat", "قطوة البوقو" }, ["char_cat_about"] = new[] { "The original sky hopper", "بطلة السما الأصلية" }, ["char_basbousa"] = new[] { "Basbousa", "بسبوسة" }, ["char_basbousa_about"] = new[] { "Cute, confident, always in style", "كيوت وواثقة وكشخة دايم" },
            ["choose"] = new[] { "Choose", "اختارها" }, ["chosen"] = new[] { "Selected", "مختارة" }, ["char_hint"] = new[] { "Drag to spin them around", "اسحب بالماوس عشان تلفهم" }, ["char_hint_pad"] = new[] { "Spin them with the right stick", "لفهم بالعصا اليمين" }, ["char_ok"] = new[] { "{0} is ready to bounce!", "{0} جاهزة للنط!" },
            ["npc_omar"] = new[] { "Omar", "عمر" },
            ["npc_dhari"] = new[] { "Dhari", "ضاري" },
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
