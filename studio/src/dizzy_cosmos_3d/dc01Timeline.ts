import { EpisodeTimeline } from './compiler/episodeTypes';

// Auto-generated from dc01_words.json (Exclusive Designed Voice YdX4MuLZR6k2eaF9OH8l)
export const DC01_TIMELINE: EpisodeTimeline = {
  "episodeCode": "DC-01",
  "title": "Gravity Was NEVER a Force. What Is It Actually Made Of?",
  "fps": 30,
  "width": 1920,
  "height": 1080,
  "totalDurationSec": 884.145,
  "totalFrames": 26525,
  "scenes": [
    {
      "id": "hook_01_mug_drop",
      "kind": "mug_drop_hook",
      "startSec": 0.0,
      "endSec": 9.28,
      "params": {
        "mode": "hook"
      },
      "callouts": [
        {
          "atSec": 0.2,
          "outSec": 4.64,
          "text": "Your coffee mug slips from your hand.",
          "zone": "bottom",
          "accent": "ivory",
          "sizePx": 44
        }
      ]
    },
    {
      "id": "hook_02_elevator",
      "kind": "perspective_elevator",
      "startSec": 9.28,
      "endSec": 17.52,
      "params": {
        "mode": "freefall",
        "snapAtSec": 1.9,
        "rushAtSec": 3.8,
        "headline": "The floor rushes up",
        "subline": "at 9.8 m/s\u00b2"
      }
    },
    {
      "id": "hook_03_twin_clocks",
      "kind": "twin_clocks",
      "startSec": 17.52,
      "endSec": 24.98,
      "params": {
        "leftTitle": "Ticks faster",
        "leftSub": "At your head",
        "rightTitle": "Ticks slower",
        "rightSub": "At the floor",
        "bridgeLabel": "33 cm higher"
      }
    },
    {
      "id": "hook_04_earth_3d",
      "kind": "spacetime_earth_3d",
      "startSec": 24.98,
      "endSec": 45.531,
      "callouts": [
        {
          "atSec": 0.2,
          "outSec": 3.2,
          "text": "Earth bends time, and you're sitting in the bend.",
          "zone": "bottom",
          "accent": "ivory",
          "sizePx": 44
        },
        {
          "atSec": 3.4,
          "outSec": 6.2,
          "text": "So what is gravity actually made of?",
          "zone": "top",
          "accent": "gold",
          "sizePx": 54
        },
        {
          "atSec": 6.4,
          "outSec": 9.4,
          "text": "Why would slower time make a mug fall?",
          "zone": "bottom",
          "accent": "ivory",
          "sizePx": 50
        },
        {
          "atSec": 9.6,
          "text": "Seven levels down.",
          "subtext": "Where our best physics runs out.",
          "zone": "top",
          "accent": "gold",
          "sizePx": 56
        }
      ]
    },
    {
      "id": "l1_00_title",
      "kind": "chapter_title",
      "startSec": 45.531,
      "endSec": 49.48,
      "params": {
        "level": "Level 01",
        "heading": "The Pulling Force",
        "subtitle": "Isaac Newton, 1687"
      }
    },
    {
      "id": "l1_01_orbit_inverse",
      "kind": "orbit_inverse_square",
      "startSec": 49.48,
      "endSec": 93.6,
      "params": {
        "mode": "inverse_square"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 12.0,
          "text": "Double the distance, the pull drops to a quarter.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 44
        },
        {
          "atSec": 14.0,
          "text": "The Moon is falling right now, and keeps missing.",
          "zone": "top",
          "accent": "gold",
          "sizePx": 46
        }
      ]
    },
    {
      "id": "l1_02_bentley_absurdity",
      "kind": "orbit_inverse_square",
      "startSec": 93.6,
      "endSec": 138.44,
      "params": {
        "mode": "bentley_letter"
      },
      "callouts": [
        {
          "atSec": 0.5,
          "outSec": 16.0,
          "text": "Newton did not believe his own pulling story.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 46
        },
        {
          "atSec": 17.0,
          "text": "He knew how hard Earth pulls, never how.",
          "zone": "top",
          "accent": "ember",
          "sizePx": 46
        }
      ]
    },
    {
      "id": "l1_03_sun_vanish_crack",
      "kind": "sun_vanish_race",
      "startSec": 138.44,
      "endSec": 165.502,
      "params": {
        "mode": "newton_crack"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 14.0,
          "text": "What if the Sun vanished right now?",
          "zone": "top",
          "accent": "gold",
          "sizePx": 52
        },
        {
          "atSec": 15.0,
          "text": "Gravity cannot outrun light.",
          "zone": "top",
          "accent": "ember",
          "sizePx": 52
        }
      ]
    },
    {
      "id": "l2_00_title",
      "kind": "chapter_title",
      "startSec": 165.502,
      "endSec": 168.26,
      "params": {
        "level": "Level 02",
        "heading": "The Hammer and the Feather",
        "subtitle": "Apollo 15, 1971"
      }
    },
    {
      "id": "l2_01_apollo15",
      "kind": "apollo15_vacuum",
      "startSec": 168.26,
      "endSec": 224.942,
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 24.0,
          "text": "Apollo 15: Hammer and feather dropped in lunar vacuum.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 44
        },
        {
          "atSec": 25.0,
          "text": "Why would a pulling force cancel mass so perfectly?",
          "zone": "top",
          "accent": "gold",
          "sizePx": 46
        }
      ]
    },
    {
      "id": "l3_00_title",
      "kind": "chapter_title",
      "startSec": 224.942,
      "endSec": 241.96,
      "params": {
        "level": "Level 03",
        "heading": "The Happiest Thought",
        "subtitle": "Albert Einstein, Bern 1907"
      },
      "callouts": [
        {
          "atSec": 4.2,
          "text": "A person falling freely feels zero weight.",
          "zone": "bottom",
          "accent": "gold",
          "sizePx": 44
        }
      ]
    },
    {
      "id": "l3_01_freefall_box",
      "kind": "perspective_elevator",
      "startSec": 241.96,
      "endSec": 260.22,
      "params": {
        "mode": "freefall",
        "snapAtSec": 1.6,
        "rushAtSec": 10.0,
        "headline": "Inside free fall,",
        "subline": "gravity disappears."
      }
    },
    {
      "id": "l3_02_rocket_box",
      "kind": "perspective_elevator",
      "startSec": 260.22,
      "endSec": 288.04,
      "params": {
        "mode": "rocket",
        "headline": "Deep-space rocket",
        "subline": "Accelerating at 9.8 m/s\u00b2"
      },
      "callouts": [
        {
          "atSec": 12.0,
          "text": "The Equivalence Principle: indistinguishable.",
          "zone": "bottom",
          "accent": "gold",
          "sizePx": 44
        }
      ]
    },
    {
      "id": "l3_03_floor_push",
      "kind": "perspective_elevator",
      "startSec": 288.04,
      "endSec": 349.516,
      "params": {
        "mode": "floor_push",
        "headline": "The floor pushes you up.",
        "subline": "Electromagnetic force."
      },
      "callouts": [
        {
          "atSec": 20.0,
          "outSec": 40.0,
          "text": "Your scale measures upward push, not downward pull.",
          "zone": "bottom",
          "accent": "ivory",
          "sizePx": 42
        },
        {
          "atSec": 41.0,
          "text": "Why isn't Earth expanding? Straight lines are bent.",
          "zone": "bottom",
          "accent": "gold",
          "sizePx": 44
        }
      ]
    },
    {
      "id": "l4_00_title",
      "kind": "chapter_title",
      "startSec": 349.516,
      "endSec": 352.02,
      "params": {
        "level": "Level 04",
        "heading": "Spacetime",
        "subtitle": "General Relativity, 1915"
      }
    },
    {
      "id": "l4_01_spacetime_earth",
      "kind": "spacetime_earth_3d",
      "startSec": 352.02,
      "endSec": 369.86,
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 8.0,
          "text": "Gravity is the curvature of 4D spacetime.",
          "zone": "top",
          "accent": "gold",
          "sizePx": 50
        },
        {
          "atSec": 8.5,
          "text": "3 dimensions of space + 1 dimension of time.",
          "zone": "bottom",
          "accent": "ivory",
          "sizePx": 46
        }
      ]
    },
    {
      "id": "l4_02_curved_geodesic",
      "kind": "curved_geodesic_3d",
      "startSec": 369.86,
      "endSec": 393.7,
      "callouts": [
        {
          "atSec": 0.4,
          "text": "Straightest paths bend inward around Earth.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 46
        },
        {
          "atSec": 3.0,
          "outSec": 14.0,
          "text": "Free fall = straight path",
          "subtext": "No pulling force acts on the mug.",
          "zone": "right",
          "accent": "gold",
          "sizePx": 44
        },
        {
          "atSec": 14.5,
          "text": "The ground pushes you off",
          "subtext": "That push is what you feel as weight.",
          "zone": "right",
          "accent": "ember",
          "sizePx": 44
        }
      ]
    },
    {
      "id": "l4_03_rubber_to_time",
      "kind": "rubber_sheet_shatter",
      "startSec": 393.7,
      "endSec": 474.012,
      "params": {
        "shatterAtSec": 10.5,
        "morphTimeAtSec": 40.54
      },
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 39.04,
          "text": "Why the classroom rubber sheet is circular.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 46
        },
        {
          "atSec": 41.04,
          "text": "You are always moving through time.",
          "zone": "top",
          "accent": "gold",
          "sizePx": 50
        }
      ]
    },
    {
      "id": "l5_00_title",
      "kind": "chapter_title",
      "startSec": 474.012,
      "endSec": 476.84,
      "params": {
        "level": "Level 05",
        "heading": "The Proof",
        "subtitle": "Measured in Three Real Labs"
      }
    },
    {
      "id": "l5_01_harvard_tower",
      "kind": "harvard_tower_gamma",
      "startSec": 476.84,
      "endSec": 508.012,
      "callouts": [
        {
          "atSec": 0.4,
          "text": "First direct test of bent time inside a building.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 44
        }
      ]
    },
    {
      "id": "l5_02_nist_clocks",
      "kind": "twin_clocks",
      "startSec": 508.012,
      "endSec": 562.56,
      "params": {
        "leftTitle": "NIST Clock A (+33 cm)",
        "leftSub": "Ticks faster (1 stair step)",
        "rightTitle": "NIST Clock B (Base)",
        "rightSub": "Ticks slower",
        "bridgeLabel": "33 cm lift (75 m fiber)"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 24.0,
          "text": "NIST Boulder, Colorado (2010): Two aluminum ion clocks.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 44
        },
        {
          "atSec": 25.0,
          "text": "Your head ages ~90 billionths of a second faster.",
          "zone": "top",
          "accent": "gold",
          "sizePx": 46
        }
      ]
    },
    {
      "id": "l5_03_gps_3d",
      "kind": "gps_satellite_3d",
      "startSec": 562.56,
      "endSec": 614.202,
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 18.0,
          "text": "GPS Satellites: 20,200 km above Earth",
          "subtext": "General Relativity: +45 microseconds / day",
          "zone": "top",
          "accent": "gold",
          "sizePx": 48
        },
        {
          "atSec": 18.5,
          "outSec": 34.0,
          "text": "+45 us (gravity) - 7 us (speed) = +38 us / day",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 46
        },
        {
          "atSec": 34.5,
          "text": "Without Einstein: 10 km map drift every single day.",
          "zone": "top",
          "accent": "ember",
          "sizePx": 48
        }
      ]
    },
    {
      "id": "l6_00_title",
      "kind": "chapter_title",
      "startSec": 614.202,
      "endSec": 617.6,
      "params": {
        "level": "Level 06",
        "heading": "Spacetime Can Shake",
        "subtitle": "Gravitational Waves, 2015 & 2017"
      }
    },
    {
      "id": "l6_01_black_holes",
      "kind": "ligo_gravitational_waves",
      "startSec": 617.6,
      "endSec": 648.88,
      "params": {
        "mode": "black_holes"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "text": "A pulling force has nothing to ripple. Spacetime does.",
          "zone": "top",
          "accent": "gold",
          "sizePx": 46
        }
      ]
    },
    {
      "id": "l6_02_ligo_arms",
      "kind": "ligo_gravitational_waves",
      "startSec": 648.88,
      "endSec": 650.88,
      "params": {
        "mode": "ligo_arms"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "text": "Catching a ripple smaller than a single proton.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 46
        }
      ]
    },
    {
      "id": "l6_03_neutron_race",
      "kind": "ligo_gravitational_waves",
      "startSec": 650.88,
      "endSec": 717.89,
      "params": {
        "mode": "neutron_race"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "text": "A 130-million-year cosmic race.",
          "zone": "top",
          "accent": "gold",
          "sizePx": 48
        }
      ]
    },
    {
      "id": "l6_04_newton_fixed",
      "kind": "sun_vanish_race",
      "startSec": 717.89,
      "endSec": 737.37,
      "params": {
        "mode": "einstein_fixed"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "text": "Newton's 324-year absurdity, finally solved.",
          "zone": "top",
          "accent": "gold",
          "sizePx": 50
        }
      ]
    },
    {
      "id": "l7_00_title",
      "kind": "chapter_title",
      "startSec": 737.37,
      "endSec": 740.62,
      "params": {
        "level": "Level 07",
        "heading": "What Is It Actually Made Of?",
        "subtitle": "The Edge of Known Physics"
      }
    },
    {
      "id": "l7_01_earth_recap",
      "kind": "spacetime_earth_3d",
      "startSec": 740.62,
      "endSec": 770.16,
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 13.0,
          "text": "Every test went Einstein's way.",
          "subtext": "Harvard \u00b7 NIST \u00b7 GPS \u00b7 LIGO",
          "zone": "top",
          "accent": "gold",
          "sizePx": 52
        },
        {
          "atSec": 13.5,
          "text": "Ask what spacetime itself is made of, and physics goes quiet.",
          "zone": "bottom",
          "accent": "ivory",
          "sizePx": 44
        }
      ]
    },
    {
      "id": "l7_02_planck",
      "kind": "quantum_planck_graviton",
      "startSec": 770.16,
      "endSec": 793.64,
      "params": {
        "mode": "planck"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "text": "Where relativity and quantum mechanics collide.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 46
        }
      ]
    },
    {
      "id": "l7_03_graviton",
      "kind": "quantum_planck_graviton",
      "startSec": 793.64,
      "endSec": 844.48,
      "params": {
        "mode": "graviton"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 24.0,
          "text": "Could gravity have a particle?",
          "zone": "top",
          "accent": "gold",
          "sizePx": 50
        },
        {
          "atSec": 25.0,
          "text": "Tested scale: bent time. Underneath: unknown.",
          "zone": "top",
          "accent": "ivory",
          "sizePx": 46
        }
      ]
    },
    {
      "id": "l7_04_mug_callback",
      "kind": "mug_drop_hook",
      "startSec": 844.48,
      "endSec": 865.64,
      "params": {
        "mode": "outro"
      },
      "callouts": [
        {
          "atSec": 0.4,
          "outSec": 9.5,
          "text": "The freest object in your kitchen.",
          "zone": "top",
          "accent": "gold",
          "sizePx": 52
        },
        {
          "atSec": 10.0,
          "text": "Sliding straight through bent time.",
          "zone": "bottom",
          "accent": "ivory",
          "sizePx": 48
        }
      ]
    },
    {
      "id": "l7_05_binge_cliffhanger",
      "kind": "quantum_planck_graviton",
      "startSec": 865.64,
      "endSec": 884.145,
      "params": {
        "mode": "cliffhanger"
      }
    }
  ]
};
