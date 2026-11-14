{
  "protocol": "std-ftu/1",
  "schema_version": 1,
  "ftu": {
    "external_binary_observation": "F",
    "internal_before_checks": "U",
    "internal_assertion_success": "T",
    "truth_sequence": "TTTTTTT",
    "verified_gate_count": 7,
    "cycle_complete": true,
    "scope": "finite mathematical/software model, not physical BIOS/kernel observation"
  },
  "exit_domain": {
    "start": 0,
    "end": 255,
    "count": 256
  },
  "status_bit_15": "(exit >> 7) & 1 (bit15 of synthetic exit<<8; NOT OS process status)",
  "complement_rule": "(-exit) % 256",
  "exit_base": 85,
  "complement_base": 15,
  "boundary": {
    "lcm_15_85": 255,
    "255_plus_1": 256
  },
  "std::": {
    "schema": "std-ftu/1",
    "exit_bar": {
      "left": {
        "radix": 15,
        "projection": "complement",
        "layer_labels": [
          "C shell",
          "F core"
        ]
      },
      "right": {
        "radix": 85,
        "projection": "exit",
        "layer_labels": [
          "BIOS (symbolic)"
        ]
      },
      "outer": {
        "radix": 256,
        "role": "observable exit domain"
      },
      "coupling": "stdin -> stdout -> stdin (explicit protocol feedback)",
      "modulus": 256,
      "status_rule": "(exit >> 7) & 1",
      "special_splits": {
        "exit": 255,
        "complement": 1,
        "ratio": "1/255"
      }
    },
    "ftu": {
      "external": "F",
      "initial_internal": "U",
      "sealed_internal": "TTTTTTT"
    },
    "geometry_verification": "two hypotheses remain undecided"
  },
  "checks": [
    {
      "ordinal": 1,
      "code": "C1",
      "verdict": "T",
      "description": "256 unique ordered exit states",
      "evidence": {
        "actual_count": 256,
        "unique_count": 256
      }
    },
    {
      "ordinal": 2,
      "code": "C2",
      "verdict": "T",
      "description": "mod-256 closure + involution; fixed points 0 and 128",
      "evidence": {
        "self_complements": [
          0,
          128
        ]
      }
    },
    {
      "ordinal": 3,
      "code": "C3",
      "verdict": "T",
      "description": "two-sided Base85/Base15 codec roundtrips",
      "evidence": {
        "base85_width": 2,
        "base15_width": 3,
        "checked_pairs": 256
      }
    },
    {
      "ordinal": 4,
      "code": "C4",
      "verdict": "T",
      "description": "exact rational splits (including complement/exit = 1/255)",
      "evidence": {
        "exemplar_exit": 255,
        "ratio": "1/255",
        "zero_denominator": "undefined"
      }
    },
    {
      "ordinal": 5,
      "code": "C5",
      "verdict": "T",
      "description": "synthetic bit15 and phase128 reconstruct BOTH ends",
      "evidence": {
        "equal_status_cases": [
          0,
          128
        ],
        "changed_status_cases": 254
      }
    },
    {
      "ordinal": 6,
      "code": "C6",
      "verdict": "T",
      "description": "dual-remainder signature separates 256 states, symbols are typed",
      "evidence": {
        "unique_85_15": 256,
        "unique_16_64": 64,
        "hash_as_base85_digit_at": [
          63,
          148,
          233
        ],
        "pipe_as_base85_digit_at": [
          82,
          167,
          252
        ]
      }
    },
    {
      "ordinal": 7,
      "code": "C7",
      "verdict": "T",
      "description": "stdin/stdout typed-wire feedback and complete 256-step sweep",
      "evidence": {
        "feedback_cycles": 256,
        "sweep_steps": 256,
        "last_sweep_value": 0
      }
    }
  ],
  "geometry": {
    "fixed_outer_anchor": "C++",
    "forbidden_label": "F++",
    "observations_matching_under_both": [
      "C_to_F",
      "F_to_F",
      "F_to_outside",
      "inside_C_to_C"
    ],
    "discriminating_probe": [
      {
        "path": "along_C",
        "boundary": "C",
        "observer": "#C",
        "observed": false
      }
    ],
    "orientation_decided": false,
    "reason": "exit arithmetic contains no measured observer coordinates; along_C is unobserved",
    "boundary_hypothesis": [
      {
        "path": "C_to_F",
        "label": "#F",
        "origin": "C",
        "target": "F",
        "crossed_boundary": true,
        "hypothesis": "boundary",
        "observed": true
      },
      {
        "path": "F_to_F",
        "label": "F",
        "origin": "F",
        "target": "F",
        "crossed_boundary": false,
        "hypothesis": "boundary",
        "observed": true
      },
      {
        "path": "F_to_outside",
        "label": "C++",
        "origin": "F",
        "target": "outside",
        "crossed_boundary": true,
        "hypothesis": "boundary",
        "observed": true
      },
      {
        "path": "inside_C_to_C",
        "label": "C#",
        "origin": "C_inner",
        "target": "C",
        "crossed_boundary": true,
        "hypothesis": "boundary",
        "observed": true
      },
      {
        "path": "along_C",
        "label": "C",
        "origin": "C",
        "target": "C",
        "crossed_boundary": false,
        "hypothesis": "boundary",
        "observed": false
      }
    ],
    "observer_hypothesis": [
      {
        "path": "C_to_F",
        "label": "#F",
        "origin": "C",
        "target": "F",
        "crossed_boundary": true,
        "hypothesis": "observer",
        "observed": true
      },
      {
        "path": "F_to_F",
        "label": "F",
        "origin": "F",
        "target": "F",
        "crossed_boundary": false,
        "hypothesis": "observer",
        "observed": true
      },
      {
        "path": "F_to_outside",
        "label": "C++",
        "origin": "F",
        "target": "outside",
        "crossed_boundary": true,
        "hypothesis": "observer",
        "observed": true
      },
      {
        "path": "inside_C_to_C",
        "label": "C#",
        "origin": "C_inner",
        "target": "C",
        "crossed_boundary": true,
        "hypothesis": "observer",
        "observed": true
      },
      {
        "path": "along_C",
        "label": "#C",
        "origin": "C",
        "target": "C",
        "crossed_boundary": false,
        "hypothesis": "observer",
        "observed": false
      }
    ]
  },
  "control": {
    "85_15_signatures": 256,
    "16_64_signatures": 64,
    "self_complement_exits": [
      0,
      128
    ],
    "status_equal_exits": [
      0,
      128
    ]
  }
}
