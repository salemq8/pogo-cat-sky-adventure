using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PogoCat
{
    /// <summary>Invisible area over a 3D character: hover or move here to look at them, drag to spin, confirm to choose.</summary>
    public class CharacterCard : Selectable, IPointerClickHandler, ISubmitHandler, IBeginDragHandler, IDragHandler, IEndDragHandler
    {
        public Action focus, choose, release; public Action<float> drag; bool dragged;
        public override void OnSelect(BaseEventData e) { base.OnSelect(e); if (AudioHub.I != null && Time.unscaledTime - GameUI.ShownAt > 0.15f) AudioHub.I.Play("ui_move", 0.7f); focus?.Invoke(); }
        public override void OnPointerEnter(PointerEventData e) { base.OnPointerEnter(e); if (!e.dragging) Select(); }
        public void OnBeginDrag(PointerEventData e) { dragged = true; Select(); }
        public void OnDrag(PointerEventData e) => drag?.Invoke(e.delta.x * 1920f / Mathf.Max(1, Screen.width));
        public void OnEndDrag(PointerEventData e) { dragged = false; release?.Invoke(); }
        public void OnPointerClick(PointerEventData e) { if (!dragged && !e.dragging) { Select(); focus?.Invoke(); } }
        public void OnSubmit(BaseEventData e) => choose?.Invoke();
    }
}
