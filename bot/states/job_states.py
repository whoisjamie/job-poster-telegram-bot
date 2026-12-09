# bot/states/job_states.py

from aiogram.fsm.state import StatesGroup, State

class CreateJob(StatesGroup):
    # This class defines a group of states for the job creation process.

    title = State()          # Waiting for the user to enter the job title
    company = State()        # Waiting for the company name
    location = State()       # Waiting for the location
    work_format = State()    # Waiting for the work format (remote/on-site)
    description = State()    # Waiting for the job description
    contact = State()        # Waiting for the application contact