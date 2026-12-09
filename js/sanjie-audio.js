/**
 * sanjie-audio.js — Cross-Page Studio Ghibli Acoustic Soundtrack & Auto-Ducking Controller
 * Shared across index.html, hyperframe.html, posters.html, manga.html, and guardians/*.html.
 */
(function (global) {
  "use strict";

  const REDUCED_MOTION =
    typeof window !== "undefined" &&
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const STORAGE_KEY = "sanjie_bgm_v1";
  const TRACKS = {
    breeze: { file: "whispers_in_the_breeze.mp3", label: "Whispers in the Breeze" },
    starlight: { file: "starlight_scroll.mp3", label: "Starlight Scroll" },
    odyssey: { file: "four_realms_odyssey.mp3", label: "Four Realms" },
    sanctuary: { file: "lantern_sanctuary.mp3", label: "Lantern Sanctuary" },
  };
  const TRACK_KEYS = ["breeze", "starlight", "odyssey", "sanctuary"];

  function detectAudioBase() {
    const scripts = document.getElementsByTagName("script");
    for (let i = scripts.length - 1; i >= 0; i--) {
      const src = scripts[i].getAttribute("src") || "";
      if (src.indexOf("sanjie-audio.js") !== -1) {
        return src.replace(/js\/sanjie-audio\.js.*$/, "") + "assets/audio/";
      }
    }
    return location.pathname.indexOf("/guardians/") !== -1 ? "../assets/audio/" : "assets/audio/";
  }

  function loadPrefs(defaultTrack) {
    let saved = { enabled: true, track: defaultTrack, volume: 0.62 };
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const p = JSON.parse(raw);
        if (typeof p.enabled === "boolean") saved.enabled = p.enabled;
        if (p.track && TRACKS[p.track]) saved.track = p.track;
        if (typeof p.volume === "number") saved.volume = Math.max(0.25, Math.min(0.85, p.volume));
      }
    } catch (_) {}
    if (!TRACKS[saved.track]) saved.track = "breeze";
    return saved;
  }

  function savePrefs(state) {
    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({ enabled: state.enabled, track: state.track, volume: state.targetVol })
      );
    } catch (_) {}
  }

  function initAudio() {
    const bodyTrack = (document.body && document.body.getAttribute("data-bgm-track")) || "breeze";
    const prefs = loadPrefs(TRACKS[bodyTrack] ? bodyTrack : "breeze");
    const baseUrl = detectAudioBase();

    const state = {
      enabled: prefs.enabled && !REDUCED_MOTION,
      track: bodyTrack && TRACKS[bodyTrack] ? bodyTrack : prefs.track,
      targetVol: prefs.volume || 0.62,
      ducked: false,
      blockedByAutoplay: false,
      audio: null,
      fadeTimer: null,
      unlockBound: false,
    };

    const audio = new Audio();
    audio.loop = true;
    audio.preload = "none";
    audio.volume = 0;
    state.audio = audio;

    function resolveSrc(trackKey) {
      const meta = TRACKS[trackKey] || TRACKS.breeze;
      return baseUrl + meta.file;
    }

    function rampVolume(goalVol, ms) {
      clearInterval(state.fadeTimer);
      const start = audio.volume;
      const steps = Math.max(1, Math.round((ms || 420) / 30));
      let i = 0;
      state.fadeTimer = setInterval(() => {
        i += 1;
        const t = i / steps;
        audio.volume = Math.max(0, Math.min(1, start + (goalVol - start) * t));
        if (i >= steps) {
          clearInterval(state.fadeTimer);
          audio.volume = goalVol;
          if (goalVol === 0 && !state.enabled) {
            try {
              audio.pause();
            } catch (_) {}
          }
        }
      }, 30);
    }

    function hasActiveAudibleVideo() {
      const vids = document.querySelectorAll("video");
      for (let i = 0; i < vids.length; i++) {
        const v = vids[i];
        if (!v.paused && !v.ended && !v.muted && v.volume > 0) return true;
      }
      return false;
    }

    function syncVideoDuck() {
      const shouldDuck = hasActiveAudibleVideo();
      state.ducked = shouldDuck;
      if (!state.enabled) return;
      if (shouldDuck) {
        rampVolume(0, 260);
      } else {
        if (audio.paused) {
          audio.play().catch(() => {});
        }
        rampVolume(state.targetVol, 520);
      }
    }

    function updateUI() {
      const meta = TRACKS[state.track] || TRACKS.starlight;
      const activelyPlaying = state.enabled && !state.blockedByAutoplay;
      document.querySelectorAll("[data-bgm-toggle]").forEach((btn) => {
        btn.setAttribute("aria-pressed", String(activelyPlaying));
        btn.classList.toggle("is-active", activelyPlaying);
        const mode = btn.getAttribute("data-bgm-compact");
        if (mode === "icon") {
          btn.textContent = activelyPlaying ? "♫" : "♪";
          btn.title = state.blockedByAutoplay
            ? `Click to start ${meta.label}`
            : state.enabled
            ? `Pause BGM (${meta.label})`
            : `Play ${meta.label}`;
        } else {
          btn.textContent = activelyPlaying
            ? "🎵 Music: ON"
            : state.blockedByAutoplay
            ? "🎵 Play Music"
            : "🎵 Music";
          btn.title = activelyPlaying
            ? `Playing: ${meta.label} (Click to pause)`
            : `Play Ghibli Soundtrack (${meta.label})`;
        }
      });
      document.querySelectorAll("[data-bgm-cycle]").forEach((btn) => {
        btn.title = `Current: ${meta.label} · Click to switch soundtrack`;
      });
      document.querySelectorAll("[data-bgm-label]").forEach((el) => {
        el.textContent = meta.label;
      });
    }

    function attemptPlay() {
      if (!state.enabled) return;
      if (!audio.getAttribute("data-loaded-track") || audio.getAttribute("data-loaded-track") !== state.track) {
        audio.src = resolveSrc(state.track);
        audio.setAttribute("data-loaded-track", state.track);
      }
      state.ducked = hasActiveAudibleVideo();
      if (!state.ducked) {
        audio.volume = Math.max(audio.volume, 0.22);
      }
      const p = audio.play();
      if (p && typeof p.then === "function") {
        p.then(() => {
          state.blockedByAutoplay = false;
          state.ducked = hasActiveAudibleVideo();
          updateUI();
          rampVolume(state.ducked ? 0 : state.targetVol, 420);
        }).catch(() => {
          state.blockedByAutoplay = true;
          updateUI();
          bindFirstGestureUnlock();
        });
      }
    }

    function bindFirstGestureUnlock() {
      if (state.unlockBound) return;
      state.unlockBound = true;
      const evs = ["pointerdown", "mousedown", "touchstart", "keydown"];
      const onGesture = (e) => {
        if (!state.enabled) return;
        // Let the explicit toggle button click handle its own start/pause cleanly
        if (e.target && e.target.closest && e.target.closest("[data-bgm-toggle], [data-bgm-cycle]")) {
          return;
        }
        if (audio.paused) {
          state.blockedByAutoplay = false;
          attemptPlay();
        }
        evs.forEach((ev) => window.removeEventListener(ev, onGesture, true));
        state.unlockBound = false;
      };
      evs.forEach((ev) => window.addEventListener(ev, onGesture, { passive: true, capture: true }));
    }

    const api = {
      play(trackKey) {
        if (trackKey && TRACKS[trackKey] && trackKey !== state.track) {
          state.track = trackKey;
          audio.removeAttribute("data-loaded-track");
        }
        state.enabled = true;
        state.blockedByAutoplay = false;
        savePrefs(state);
        updateUI();
        attemptPlay();
        return true;
      },
      pause() {
        state.enabled = false;
        state.blockedByAutoplay = false;
        savePrefs(state);
        updateUI();
        rampVolume(0, 320);
        return false;
      },
      toggle() {
        if (!state.enabled || (state.blockedByAutoplay && audio.paused)) {
          return api.play();
        }
        return api.pause();
      },
      cycleTrack() {
        const idx = (TRACK_KEYS.indexOf(state.track) + 1) % TRACK_KEYS.length;
        state.track = TRACK_KEYS[idx];
        audio.removeAttribute("data-loaded-track");
        savePrefs(state);
        updateUI();
        if (state.enabled) {
          attemptPlay();
        } else {
          api.play();
        }
        return TRACKS[state.track];
      },
      isEnabled() {
        return state.enabled;
      },
      currentTrack() {
        return TRACKS[state.track];
      },
      debugState() {
        return {
          enabled: state.enabled,
          paused: audio.paused,
          currentTime: audio.currentTime,
          volume: audio.volume,
          readyState: audio.readyState,
          src: audio.src,
          track: state.track,
        };
      },
    };

    document.addEventListener("click", (e) => {
      const tog = e.target.closest("[data-bgm-toggle]");
      if (tog) {
        api.toggle();
        return;
      }
      const cyc = e.target.closest("[data-bgm-cycle]");
      if (cyc) {
        api.cycleTrack();
      }
    });

    ["play", "pause", "ended", "volumechange"].forEach((ev) => {
      document.addEventListener(
        ev,
        (e) => {
          if (e.target && e.target.tagName === "VIDEO") {
            syncVideoDuck();
          }
        },
        true
      );
    });

    updateUI();
    if (state.enabled) {
      attemptPlay();
    }

    global.addEventListener("pagehide", () => {
      clearInterval(state.fadeTimer);
      try {
        if (!audio.paused) audio.pause();
      } catch (_) {}
    });

    global.SanJieAudio = api;
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAudio);
  } else {
    initAudio();
  }
})(window);
