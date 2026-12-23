using UnityEngine;

namespace PogoCat
{
    /// <summary>Colours and light of one world.</summary>
    public class Theme
    {
        public string nameEn, nameAr;
        public Color top, mid, horizon, bottom, sun, light, skyLight, groundLight, shadowTint, rim, cloudLight, cloudDark, uiAccent;
        public float lightPower = 1.25f, sunSize = 0.9985f, glow = 0.6f, stars, wisps = 0.35f, aurora, sunPitch = 48, sunYaw = -35;
        public Color grass, grassLight, lip, rock, rockDark, deck, deckAlt, deckSide, accentMove, accentStone, stone;
        public string[] trees; public string[] flowers;

        static Color C(string h) { ColorUtility.TryParseHtmlString("#" + h, out var c); return c; }
        static Color L(string h) => C(h).linear;

        public static Theme Get(World w) => All[(int)w];
        public static readonly Theme[] All =
        {
            new Theme { nameEn = "Morning Meadow", nameAr = "مرج الصباح", top = L("3B8DE0"), mid = L("7CC4F2"), horizon = L("E4F4FF"), bottom = L("CDE9FC"), sun = L("FFF3CF"), light = L("FFF0D2"), skyLight = L("9CC8F5"), groundLight = L("8FA98F"), shadowTint = L("6D86C9"), rim = L("FFF6DE"),
                cloudLight = L("FFFFFF"), cloudDark = L("B9D6F2"), uiAccent = C("FF8A3D"), grass = C("6CC551"), grassLight = C("A8E067"), lip = C("4FA348"), rock = C("C79A72"), rockDark = C("7E5A52"), deck = C("F2C078"), deckAlt = C("E8AE63"), deckSide = C("B87843"), accentMove = C("2FB5AC"), accentStone = C("FF8FA3"), stone = C("F3EADB"), trees = new[] { "Tree", "Pine", "Tree" }, flowers = new[] { "FlowerA", "FlowerC", "Grass" } },
            new Theme { nameEn = "Sunset Carousel", nameAr = "دوّامة الغروب", top = L("5B4FB0"), mid = L("E9789B"), horizon = L("FFCF8A"), bottom = L("F2A0A6"), sun = L("FFE2A0"), light = L("FFC890"), skyLight = L("B79AE0"), groundLight = L("C98686"), shadowTint = L("8A5FB8"), rim = L("FFD9A8"), sunPitch = 24, sunYaw = -58, lightPower = 1.35f, sunSize = 0.9965f, glow = 1.1f, wisps = 0.55f,
                cloudLight = L("FFE0C2"), cloudDark = L("D98BB0"), uiAccent = C("FF6B6B"), grass = C("D99A3E"), grassLight = C("F7CB63"), lip = C("C07A35"), rock = C("B9736B"), rockDark = C("6C4470"), deck = C("F6B78A"), deckAlt = C("EDA274"), deckSide = C("A85F58"), accentMove = C("6C5CE0"), accentStone = C("FF7A6B"), stone = C("FFE8D2"), trees = new[] { "Maple", "Maple", "Tree" }, flowers = new[] { "FlowerC", "FlowerB", "Grass" } },
            new Theme { nameEn = "Blossom Winds", nameAr = "رياح الزهور", top = L("4AA6D8"), mid = L("A5DDF0"), horizon = L("FFE9F1"), bottom = L("D6E9FA"), sun = L("FFF7E8"), light = L("FFF1EA"), skyLight = L("B9D3F7"), groundLight = L("C9A3B5"), shadowTint = L("8C86CF"), rim = L("FFF0F5"), sunPitch = 52, sunYaw = 30, wisps = 0.6f,
                cloudLight = L("FFFFFF"), cloudDark = L("E7C6DE"), uiAccent = C("F0609A"), grass = C("7CCB7A"), grassLight = C("C8EE9A"), lip = C("5AA96E"), rock = C("C9A3B0"), rockDark = C("7C5E86"), deck = C("F7CFC0"), deckAlt = C("F0BCB0"), deckSide = C("C07F8C"), accentMove = C("35A6C9"), accentStone = C("F0609A"), stone = C("FFF2F0"), trees = new[] { "Blossom", "Blossom", "Blossom" }, flowers = new[] { "FlowerB", "FlowerA", "Grass" } },
            new Theme { nameEn = "Frosty Climb", nameAr = "الصعود الثلجي", top = L("2E6FB5"), mid = L("86C2EA"), horizon = L("D3E8F9"), bottom = L("BBD9F2"), sun = L("FFFFFF"), light = L("F7FBFF"), skyLight = L("A6CDF5"), groundLight = L("93A9CC"), shadowTint = L("6C8FD6"), rim = L("FFFFFF"), sunPitch = 38, sunYaw = -20, wisps = 0.5f, lightPower = 0.92f,
                cloudLight = L("E3F0FC"), cloudDark = L("86AEE0"), uiAccent = C("3E8FE0"), grass = C("E6F2FB"), grassLight = C("FFFFFF"), lip = C("BFDDF2"), rock = C("8FA6C6"), rockDark = C("4E5F8E"), deck = C("D9B48C"), deckAlt = C("CBA27A"), deckSide = C("8C6650"), accentMove = C("FF8A5C"), accentStone = C("4C8FE0"), stone = C("E4ECF7"), trees = new[] { "SnowPine", "SnowPine", "Crystal" }, flowers = new[] { "Crystal", "Rock1", "Rock2" } },
            new Theme { nameEn = "Starlight Crown", nameAr = "تاج النجوم", top = L("0E1440"), mid = L("2B2F7E"), horizon = L("7A63C2"), bottom = L("272B66"), sun = L("F4F0FF"), light = L("BFC6FF"), skyLight = L("5E68C8"), groundLight = L("4A3F86"), shadowTint = L("2B2F86"), rim = L("A8D8FF"), sunPitch = 44, sunYaw = 150, sunSize = 0.9972f, stars = 1, wisps = 0.18f, aurora = 1, lightPower = 1.25f, glow = 0.8f,
                cloudLight = L("8E8FE0"), cloudDark = L("3A3D8C"), uiAccent = C("7C6BFF"), grass = C("3F8F9E"), grassLight = C("76D2C0"), lip = C("2F6E88"), rock = C("7C74B8"), rockDark = C("3B3570"), deck = C("B7A4E8"), deckAlt = C("A391DA"), deckSide = C("6A58A8"), accentMove = C("FFC24D"), accentStone = C("FF7FB0"), stone = C("DAD8FF"), trees = new[] { "NightTree", "NightTree", "Lantern" }, flowers = new[] { "FlowerA", "Crystal", "Grass" } },
        };
    }
}
