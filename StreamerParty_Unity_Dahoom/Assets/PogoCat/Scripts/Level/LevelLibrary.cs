using UnityEngine;

namespace PogoCat
{
    /// <summary>All levels. To add one, append an entry: menus, saving and the automatic tester pick it up by themselves.</summary>
    public static class LevelLibrary
    {
        const SurfaceKind Wood = SurfaceKind.Wood, Stone = SurfaceKind.Stone, Ice = SurfaceKind.Ice, Cookie = SurfaceKind.Cookie, Cloth = SurfaceKind.Cloth, Metal = SurfaceKind.Metal;
        static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);

        public static readonly LevelDef[] All =
        {
            new LevelDef { number = 1, world = World.Meadow, nameEn = "Morning Meadow", nameAr = "مرج الصباح", goldTime = 45, silverTime = 75, build = b =>
            {
                b.Start(3.6f);
                b.Island(1.4f, 0, 2.6f);
                b.Island(1.8f, 0, 2.4f); b.Fish(1.4f);
                b.Turn(25).Island(2.0f, 0.2f, 2.3f).Checkpoint();
                // stairs: hold to jump high
                b.Disc(1.5f, 0.9f, 1.6f);
                b.Turn(20).Disc(1.4f, 1.0f, 1.5f);
                b.Turn(20).Disc(1.4f, 1.1f, 1.5f); b.FishAhead(0.8f, 2.3f);
                b.Island(1.7f, 0.9f, 2.4f).Checkpoint();
                // narrow bridge
                b.Turn(-45).Box(0.8f, 0, 1.7f, 6.0f);
                b.Turn(-30).Box(1.2f, 0, 1.4f, 4.6f);
                b.Island(1.4f, 0, 2.2f).Checkpoint();
                // first long jumps
                b.Turn(-20).Disc(2.2f, -0.6f, 2.0f);
                b.Island(2.7f, 0, 2.2f); b.FishAhead(1.5f, 2.0f);
                b.Island(3.0f, 0.2f, 2.3f);
                b.Turn(25).Disc(2.0f, 1.0f, 1.5f);
                b.Goal(2.4f, 0.8f);
            }},

            new LevelDef { number = 2, world = World.Sunset, nameEn = "Sunset Carousel", nameAr = "دوّامة الغروب", goldTime = 55, silverTime = 95, build = b =>
            {
                b.Start(3.4f);
                b.Box(1.8f, 0, 2.8f, 2.8f).Slide(V(1.8f, 0, 0), 6f);
                b.Island(1.8f, 0.2f, 2.1f);
                b.Turn(-20).Box(4.0f, 0, 2.6f, 2.6f).Slide(V(0, 0, 2.4f), 6.5f); b.Fish(1.7f);          // ferry
                b.Island(4.0f, 0.3f, 2.2f).Checkpoint();
                b.Turn(-25).Disc(1.5f, 0.2f, 2.6f, Stone).Spin(38);
                b.Disc(1.7f, 0.5f, 1.9f, Stone).Spin(-60);
                b.Turn(-20).Box(1.7f, 0.2f, 1.7f, 6.4f, Stone).Spin(26); b.Fish(2.0f);                  // turning beam
                b.Island(1.6f, 0.2f, 2.2f).Checkpoint();
                b.Turn(40).Box(1.5f, 1.0f, 2.6f, 2.6f).Slide(V(0, 1.0f, 0), 6.0f);                      // lifts
                b.Box(1.5f, 1.0f, 2.6f, 2.6f).Slide(V(0, 1.0f, 0), 6.0f, 0.18f);
                b.Island(1.6f, 0.9f, 2.2f).Checkpoint();
                b.Turn(25).Disc(3.1f, 0, 2.1f); b.FishAhead(1.6f, 2.1f);                                 // long jumps
                b.Disc(3.3f, 0, 2.1f);
                b.Turn(20).Box(1.8f, 0.3f, 2.5f, 2.5f).Slide(V(1.7f, 0, 0), 5.5f);
                b.Box(1.7f, 0.3f, 2.5f, 2.5f).Slide(V(1.7f, 0, 0), 5.5f, 0.3f);
                b.Goal(2.2f, 0.4f);
            }},

            new LevelDef { number = 3, world = World.Blossom, nameEn = "Blossom Winds", nameAr = "رياح الزهور", goldTime = 65, silverTime = 110, build = b =>
            {
                b.Start(3.4f);
                b.Box(1.5f, 0, 5.0f, 6.0f, Wood); b.Wind(4.0f, 4.5f, V(4.0f, 0, 0));                    // feel the breeze
                b.Island(2.0f, 0, 2.2f); b.Fish(1.6f);
                b.Turn(30).Box(1.4f, 0.2f, 2.2f, 8.0f, Wood); b.Wind(4.2f, 5.0f, V(-6.5f, 0, 0), 5.0f);  // gusts on a bridge
                b.Island(1.5f, 0.2f, 2.2f).Checkpoint();
                b.Turn(-35).Disc(1.6f, 0.2f, 1.8f, Cloth).Tilt();                                         // wobbly plates
                b.Disc(1.6f, 0.4f, 1.7f, Cloth).Tilt(); b.Fish(1.8f);
                b.Turn(-15).Disc(1.7f, 0.4f, 1.6f, Cloth).Tilt(1150);
                b.Island(1.7f, 0.4f, 2.1f).Checkpoint();
                b.Turn(25).Disc(1.4f, 0.2f, 1.4f, Cookie).Crumble(1.7f);                                  // biscuits
                b.Disc(1.4f, 0.5f, 1.35f, Cookie).Crumble(1.6f);
                b.Turn(20).Disc(1.4f, 0.5f, 1.3f, Cookie).Crumble(1.5f);
                b.Turn(20).Disc(1.4f, 0.5f, 1.3f, Cookie).Crumble(1.5f); b.FishAhead(0.8f, 2.2f);
                b.Island(1.6f, 0.4f, 2.2f).Checkpoint();
                b.Turn(-30).Disc(2.4f, 2.4f, 2.4f, Stone); b.Wind(6.0f, -2.3f, V(0, 11f, 0), 0, 0, 5, 6, 2.6f, 0.8f); // updraft lift
                b.Turn(-20).Disc(3.5f, 0.1f, 2.4f, Stone); b.Wind(3.3f, 0.0f, V(0, 0, 5.0f), 0, 0, 5);       // tailwind leap
                b.Goal(2.4f, 0.3f);
            }},

            new LevelDef { number = 4, world = World.Frost, nameEn = "Frosty Climb", nameAr = "الصعود الثلجي", goldTime = 65, silverTime = 115, build = b =>
            {
                b.Start(3.4f);
                b.Box(1.4f, 0, 4.6f, 6.0f, Ice);                                                            // slippery
                b.Disc(1.2f, 0, 2.7f, Ice); b.Fish(1.4f);
                b.Island(1.3f, 0.1f, 2.3f).Checkpoint();
                b.Turn(40).Pendulum(1.3f, 4.6f, 46, 0.6f, 0);                                               // swinging yarn
                b.Island(2.6f, 0.2f, 2.0f);
                b.Pendulum(1.3f, 4.6f, 46, 0.6f, 0.25f);
                b.Island(2.6f, 0.2f, 2.0f).Checkpoint();
                b.Turn(35).Box(1.3f, 0.5f, 2.4f, 5.0f, Wood).Seesaw();                                      // seesaw
                b.Turn(25).Disc(1.7f, 1.0f, 1.6f, Stone);                                                   // spiral climb
                b.Turn(50).Disc(0.9f, 1.3f, 1.4f, Stone);
                b.Turn(50).Disc(0.9f, 1.3f, 1.3f, Stone); b.Fish(1.8f);
                b.Turn(50).Disc(0.9f, 1.4f, 1.3f, Stone);
                b.Turn(40).Island(1.2f, 1.3f, 2.1f).Checkpoint();
                b.Turn(20).Mushroom(1.2f, 0, 1.4f, 3.9f);                                                   // spring mushrooms
                b.Disc(1.1f, 3.0f, 1.8f, Stone); 
                b.Turn(-30).Mushroom(1.0f, 0.3f, 1.4f, 4.4f); b.FishAhead(0.2f, 4.2f);
                b.Disc(1.1f, 3.4f, 2.1f, Ice);
                b.Goal(1.3f, 0.2f);
            }},

            new LevelDef { number = 5, world = World.Night, nameEn = "Starlight Crown", nameAr = "تاج النجوم", goldTime = 100, silverTime = 165, build = b =>
            {
                b.Start(3.4f);
                b.Box(1.5f, 0, 4.6f, 7.0f, Wood); b.FoamWall(-1.0f, 6, 2);                                   // smash the wall
                b.Disc(1.8f, 0.2f, 3.0f, Stone); b.Sweeper(75, 5.2f); b.Fish(1.9f);                          // hop the bar
                b.Island(1.7f, 0.3f, 2.1f).Checkpoint();
                b.Turn(-30).Box(1.6f, 0.2f, 2.8f, 2.8f, Ice).Slide(V(1.4f, 0, 0), 6.5f);                     // icy ferries
                b.Box(1.5f, 0.2f, 2.8f, 2.8f, Ice).Slide(V(1.4f, 0, 0), 6.5f, 0.25f);
                b.Turn(-25).Disc(1.7f, 0.4f, 1.8f, Cloth).Tilt(); b.Wind(3.4f, 3.4f, V(4.5f, 0, 0), 5.0f);   // tilt in the wind
                b.Disc(1.6f, 0.4f, 1.7f, Cloth).Tilt(); b.Fish(1.8f);
                b.Island(1.7f, 0.3f, 2.1f).Checkpoint();
                b.Turn(-20).Disc(1.4f, 0.4f, 1.3f, Cookie).Crumble(1.4f);                                    // cookie sprint
                b.Turn(-15).Disc(1.5f, 0.5f, 1.25f, Cookie).Crumble(1.4f);
                b.Turn(-15).Disc(1.5f, 0.5f, 1.2f, Cookie).Crumble(1.3f);
                b.Disc(1.7f, 0.3f, 2.0f, Stone).Spin(50);
                b.Turn(30).Box(1.6f, 0.2f, 1.5f, 6.0f, Stone).Spin(-28);
                b.Island(1.6f, 0.3f, 2.1f).Checkpoint();
                b.Turn(35).Mushroom(1.1f, 0, 1.35f, 4.4f);                                                   // up the tower
                b.Disc(1.1f, 3.4f, 1.7f, Stone); b.Fish(1.6f);
                b.Turn(30).Box(1.4f, 1.1f, 2.4f, 2.4f, Wood).Slide(V(0, 1.0f, 0), 5.5f);
                b.Island(1.5f, 1.0f, 2.2f).Checkpoint();
                b.Turn(20).Pendulum(1.4f, 4.8f, 46, 0.62f, 0.1f);                                            // final leaps
                b.Disc(2.6f, 0, 2.1f, Stone);
                b.Disc(3.3f, 0, 2.1f, Stone);
                b.Goal(3.0f, 0.2f, 3.2f);
            }},
        };
    }
}
