window.experimentData = {
  "main": {
    "input_wh": [
      942,
      1248
    ],
    "gamma": 0.88,
    "exposure_gain": 7.833333333333333,
    "original_gray": {
      "mean": 11.543386616037889,
      "std": 5.346764452666733,
      "min": 1,
      "max": 32,
      "p01": 4.0,
      "p99": 28.0
    },
    "enhanced_gray": {
      "mean": 100.776130981545,
      "std": 40.884936633907735,
      "min": 18,
      "max": 249,
      "p01": 40.0,
      "p99": 222.0
    },
    "foreground_pixels": 303057,
    "foreground_ratio": 0.2577857055365017,
    "cutout_xywh": [
      206,
      258,
      481,
      915
    ],
    "background_wh": [
      1700,
      1260
    ],
    "placement": {
      "large_scale": 1.0,
      "small_scale_relative": 0.52,
      "large_xywh": [
        429,
        257,
        481,
        915
      ],
      "small_xywh": [
        1020,
        696,
        250,
        476
      ]
    },
    "runtime_seconds": 2.799350699999195
  },
  "studies": {
    "enhancement": {
      "Original": {
        "mean": 11.543386616037889,
        "std": 5.346764452666733,
        "min": 1,
        "max": 32,
        "p01": 4.0,
        "p99": 28.0,
        "bright_clip_ratio": 0.0
      },
      "Gamma only (0.45)": {
        "mean": 61.448748570961946,
        "std": 12.367844458152858,
        "min": 21,
        "max": 100,
        "p01": 37.0,
        "p99": 94.0,
        "bright_clip_ratio": 0.0
      },
      "Linear gain": {
        "mean": 89.88052986689532,
        "std": 42.05465478730146,
        "min": 8,
        "max": 251,
        "p01": 31.0,
        "p99": 220.0,
        "bright_clip_ratio": 2.2966682998530132e-05
      },
      "CLAHE": {
        "mean": 19.646013664325768,
        "std": 9.311208415736434,
        "min": 3,
        "max": 66,
        "p01": 9.0,
        "p99": 53.0,
        "bright_clip_ratio": 0.0
      },
      "Gain + Gamma": {
        "mean": 100.81685601420872,
        "std": 40.993465352312064,
        "min": 12,
        "max": 251,
        "p01": 39.0,
        "p99": 224.0,
        "bright_clip_ratio": 2.2966682998530132e-05
      },
      "Proposed": {
        "mean": 100.776130981545,
        "std": 40.884936633907735,
        "min": 18,
        "max": 249,
        "p01": 40.0,
        "p99": 222.0,
        "bright_clip_ratio": 0.0
      }
    },
    "gamma_sensitivity": [
      {
        "gamma": 0.65,
        "mean": 126.43987152267407,
        "std": 37.13663548442411,
        "min": 33,
        "max": 251,
        "p01": 63.0,
        "p99": 230.0
      },
      {
        "gamma": 0.75,
        "mean": 114.4562101910828,
        "std": 39.160157918446146,
        "min": 25,
        "max": 250,
        "p01": 52.0,
        "p99": 227.0
      },
      {
        "gamma": 0.88,
        "mean": 100.776130981545,
        "std": 40.884936633907735,
        "min": 18,
        "max": 249,
        "p01": 40.0,
        "p99": 222.0
      },
      {
        "gamma": 1.0,
        "mean": 89.84512715036202,
        "std": 41.993946618976175,
        "min": 13,
        "max": 249,
        "p01": 32.0,
        "p99": 218.0
      },
      {
        "gamma": 1.1,
        "mean": 82.03387670804072,
        "std": 42.45137256635755,
        "min": 10,
        "max": 248,
        "p01": 27.0,
        "p99": 215.0
      }
    ],
    "saliency": {
      "border_pixels": 38,
      "centers_lab": [
        [
          68.85900115966797,
          125.41400146484375,
          117.99400329589844
        ],
        [
          100.22799682617188,
          124.96199798583984,
          125.70999908447266
        ],
        [
          84.40499877929688,
          120.35299682617188,
          125.11900329589844
        ],
        [
          55.14899826049805,
          121.25499725341797,
          119.20099639892578
        ],
        [
          116.80000305175781,
          122.75499725341797,
          127.36599731445312
        ]
      ],
      "centers_bgr": [
        [
          79,
          66,
          49
        ],
        [
          95,
          94,
          85
        ],
        [
          82,
          81,
          60
        ],
        [
          65,
          55,
          29
        ],
        [
          110,
          111,
          99
        ]
      ]
    },
    "segmentation": {
      "Threshold 0.21": {
        "foreground_pixels": 270337,
        "foreground_ratio": 0.22995348821383854,
        "components_20px": 2,
        "largest_component_ratio": 0.9998224438386163
      },
      "Threshold 0.35": {
        "foreground_pixels": 208317,
        "foreground_ratio": 0.17719816674832597,
        "components_20px": 13,
        "largest_component_ratio": 0.9219650820624337
      },
      "Threshold 0.50": {
        "foreground_pixels": 144766,
        "foreground_ratio": 0.1231405492950079,
        "components_20px": 15,
        "largest_component_ratio": 0.8179959382727988
      },
      "GrabCut": {
        "foreground_pixels": 299377,
        "foreground_ratio": 0.25465543170559096,
        "components_20px": 1,
        "largest_component_ratio": 0.9999933194600787
      },
      "Closing": {
        "foreground_pixels": 301579,
        "foreground_ratio": 0.2565284922968044,
        "components_20px": 1,
        "largest_component_ratio": 1.0
      },
      "Largest component": {
        "foreground_pixels": 301579,
        "foreground_ratio": 0.2565284922968044,
        "components_20px": 1,
        "largest_component_ratio": 1.0
      },
      "Final": {
        "foreground_pixels": 303057,
        "foreground_ratio": 0.2577857055365017,
        "components_20px": 1,
        "largest_component_ratio": 1.0
      },
      "seed_counts": {
        "0": 669235,
        "1": 92622,
        "2": 236044,
        "3": 177715
      },
      "soft_alpha_pixels": 17106,
      "saliency_mean_inside": 0.5106069445610046,
      "saliency_mean_outside": 0.05509922280907631
    },
    "scales": [
      {
        "scale": 0.35,
        "background_wh": [
          1700,
          1260
        ],
        "large_scale": 1.0,
        "small_scale_relative": 0.35,
        "large_xywh": [
          470,
          257,
          481,
          915
        ],
        "small_xywh": [
          1061,
          852,
          168,
          320
        ]
      },
      {
        "scale": 0.52,
        "background_wh": [
          1700,
          1260
        ],
        "large_scale": 1.0,
        "small_scale_relative": 0.52,
        "large_xywh": [
          429,
          257,
          481,
          915
        ],
        "small_xywh": [
          1020,
          696,
          250,
          476
        ]
      },
      {
        "scale": 0.7,
        "background_wh": [
          1700,
          1260
        ],
        "large_scale": 1.0,
        "small_scale_relative": 0.7,
        "large_xywh": [
          386,
          257,
          481,
          915
        ],
        "small_xywh": [
          977,
          532,
          337,
          640
        ]
      }
    ],
    "backgrounds": [
      {
        "style": "apricot",
        "background_wh": [
          1800,
          1050
        ],
        "scale": 0.45,
        "large_scale": 0.985792349726776,
        "small_scale_relative": 0.45,
        "large_xywh": [
          498,
          74,
          474,
          902
        ],
        "small_xywh": [
          1089,
          570,
          213,
          406
        ]
      },
      {
        "style": "sand",
        "background_wh": [
          1200,
          850
        ],
        "scale": 0.6,
        "large_scale": 0.7978142076502732,
        "small_scale_relative": 0.6,
        "large_xywh": [
          254,
          60,
          384,
          730
        ],
        "small_xywh": [
          716,
          352,
          230,
          438
        ]
      },
      {
        "style": "rose",
        "background_wh": [
          900,
          1200
        ],
        "scale": 0.65,
        "large_scale": 0.9021609021609022,
        "small_scale_relative": 0.65,
        "large_xywh": [
          63,
          312,
          434,
          825
        ],
        "small_xywh": [
          555,
          600,
          282,
          537
        ]
      }
    ]
  }
};
