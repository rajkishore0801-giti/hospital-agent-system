hospital_state = {
    "patients": {
        "patient_1": {
            "condition": None,
            "location": None,
            "assigned_doctor": None,
            "assigned_nurse": None,
            "assigned_ventilator": None
        }
    },

    "beds": {
        "ICU_1": {"occupied": False, "ventilator_supported": True},
        "ICU_2": {"occupied": False, "ventilator_supported": True},
        "WARD_1": {"occupied": False, "ventilator_supported": False}
    },

    "ventilators": {
        "vent_1": {"available": True},
        "vent_2": {"available": True}
    },

    "doctors": {
        "doc_1": {
            "specialty": "pulmonologist",
            "on_duty": True,
            "current_patients": []
        },
        "doc_2": {
            "specialty": "orthopedic",
            "on_duty": True,
            "current_patients": []
        }
    },

    "nurses": {
        "nurse_1": {
            "on_duty": True,
            "current_patients": []
        },
        "nurse_2": {
            "on_duty": True,
            "current_patients": []
        }
    },

    "discharged_patients": {

    }
}