from agents.patient_onboarding_agent import PatientOnboardingAgent
from agents.monitoring_agent import MonitoringAgent
from agents.discharge_agent import DischargeAgent
registry = {
    #"scheduler": None,
    "patient_onboarding": PatientOnboardingAgent(),
    "monitoring_agent": MonitoringAgent(),
    "discharge_agent": DischargeAgent(),
    #"bed_allocator": None,
    #"equipment_allocator": None,
    #"compliance": None,
    #"clinical_educator": None,
    #"icu_supervisor": None,
    #"triage_agent": None,
    #"patient_interaction": None,
    #"validation_agent": None
}