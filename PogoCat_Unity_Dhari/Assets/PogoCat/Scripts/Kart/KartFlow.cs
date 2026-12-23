using System.Collections;
using UnityEngine;

namespace PogoCat
{
    /// <summary>The kart races as part of the game flow: driver stage in the menu, loading a race, the end of it.</summary>
    public partial class GameRoot
    {
        public KartRace race { get; private set; } KartStage kartStage; public KartStage KartStage => kartStage;
        public static string KartDriverId => KartDriver.Index(SaveData.I.kartDriver) >= 0 ? SaveData.I.kartDriver : Character.Current.id;

        public KartStage OpenKartStage()
        {
            if (kartStage == null) kartStage = KartStage.Create(menuStage.transform, new Vector3(0, 40, 0)); kartStage.gameObject.SetActive(true); kartStage.Order(); menuPos = kartStage.transform.position + new Vector3(0, 2.35f, 8.7f); menuRot = Quaternion.LookRotation(kartStage.transform.position + new Vector3(0, 0.42f, 0) - menuPos); camAt = menuPos + new Vector3(0, 0.9f, 2.2f); camRot = menuRot; cam.cam.fieldOfView = 42; return kartStage;
        }
        public void CloseKartStage() { if (kartStage == null || !kartStage.gameObject.activeSelf) return; kartStage.gameObject.SetActive(false); PlaceMenuCamera(); }

        public void PlayKart(int track) { Stop(); flow = StartCoroutine(KartFlow(track)); }
        IEnumerator KartFlow(int track) { state = State.Loading; Time.timeScale = 1; ui.Fade(1, 0.22f); while (!ui.Faded) yield return null; LoadKart(track); yield return null; yield return null; ui.Fade(0, 0.45f); flow = null; }

        public void LoadKart(int track, int seed = 0)
        {
            ClearLevel(); tutorial.Stop(); ui.Show(Screens.None); pogo.gameObject.SetActive(false); var def = KartTrackDef.Get(track); race = KartRace.Create(this, def.number, KartDriverId, SaveData.I.kartLevel, seed != 0 ? seed : Random.Range(1, 100000)); if (DevTools.UseBot && testing) race.world.autopilot = true;
            sky.Apply(def.world, race.art.Lowest); Shader.SetGlobalVector("_PogoFogParams", new Vector4(75, 1f / 240f, race.art.Lowest - 9, 1f / 18f)); cam.mode = ChaseCamera.Mode.Free; SaveData.I.lastTrack = def.number; SaveData.I.Save(); state = State.Playing; Cursor.lockState = testing ? CursorLockMode.None : CursorLockMode.Locked; Cursor.visible = testing;
            ui.BuildKartHud(race); ui.Tip(null, null, null); ui.HudVisible(true); AudioHub.I.Music("music_race");
        }
        void CloseRace() { if (race != null) { race.Close(); race = null; } kartStage = null; }
        public void RaceOver() { state = State.Won; ui.HudVisible(false); Cursor.lockState = CursorLockMode.None; Cursor.visible = true; ui.kartResult = race.Result; ui.Show(Screens.KartResult); }
    }
}
