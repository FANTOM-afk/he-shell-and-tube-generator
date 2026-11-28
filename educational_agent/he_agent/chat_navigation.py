"""Browser scroll behavior when opening a saved conversation."""

import json


def latest_message_scroll_script(anchor_id):
    """Follow initial layout changes briefly; stop as soon as the user interacts."""
    return """<script>
(() => {
  const doc = window.parent.document;
  const anchorId = __ANCHOR_ID__;
  const content = doc.querySelector('[data-testid="stMainBlockContainer"]');
  let active = true;
  let frame = null;
  let timer = null;
  let mutations = null;
  let resize = null;

  function jump() {
    frame = null;
    if (!active || !doc.getElementById(anchorId)) return;
    const scroller = doc.querySelector('[data-testid="stAppScrollToBottomContainer"]');
    if (scroller) {
      scroller.scrollTo({top: scroller.scrollHeight, behavior: 'auto'});
    } else {
      doc.getElementById(anchorId).scrollIntoView({block: 'end', behavior: 'auto'});
    }
  }
  function schedule() {
    if (active && frame === null) frame = window.requestAnimationFrame(jump);
  }
  function stop() {
    if (!active) return;
    active = false;
    if (frame !== null) window.cancelAnimationFrame(frame);
    if (timer !== null) window.clearTimeout(timer);
    if (mutations) mutations.disconnect();
    if (resize) resize.disconnect();
    for (const name of ['wheel', 'touchstart', 'pointerdown', 'keydown']) {
      doc.removeEventListener(name, stop, true);
    }
    window.removeEventListener('pagehide', stop);
  }
  for (const name of ['wheel', 'touchstart', 'pointerdown', 'keydown']) {
    doc.addEventListener(name, stop, {capture: true, passive: true});
  }
  if (content) {
    mutations = new MutationObserver(schedule);
    mutations.observe(content, {childList: true, subtree: true});
    resize = new ResizeObserver(schedule);
    resize.observe(content);
  }
  window.addEventListener('pagehide', stop, {once: true});
  timer = window.setTimeout(stop, 2500);
  schedule();
})();
</script>""".replace("__ANCHOR_ID__", json.dumps(anchor_id))
