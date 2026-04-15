from agents.bed_agent import BedAllocatorAgent
from agents.discharge_agent import DischargeAgent
from agents.icu_supervisor_agent import ICUSupervisorAgent
from agents.monitoring_agent import MonitoringAgent
from agents.patient_onboarding_agent import PatientOnboardingAgent


registry = {
    "patient_onboarding": PatientOnboardingAgent(),
    "bed_allocator": BedAllocatorAgent(),
    "monitoring_agent": MonitoringAgent(),
    "icu_supervisor": ICUSupervisorAgent(),
    "discharge_agent": DischargeAgent(),
}
