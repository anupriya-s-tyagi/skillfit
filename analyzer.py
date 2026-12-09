from google import genai
from dotenv import load_dotenv
from google.genai import types
load_dotenv()
client = genai.Client()

""" TESTCASE #1 PARTIAL OVERLAP """
user_skills = "prioritization, roadmapping, data literacy and analytics, UX/UI design principles, product development lifecycle management, strategic thinking, user empathy, communication, AI literacy, forecasting, emotional intelligence and leadership"
job_description = """
Objectives: Drive product- and business-planning for cross-functional teams · Analyze customer needs, market trends, partnerships from ROI and build-vs-buy perspective · Assess competitor offerings, seek differentiation · Analyze product requirements, develop programs · Develop/implement/maintain production timelines across departments · Appraise new product ideas, strategize go-to-market plans.
Responsibilities: Drive full lifecycle — research, competitor analysis, planning, positioning, requirements, roadmap, launch · Translate strategy into detailed requirements for engineering · Create product strategy docs (business cases, use cases, technical requirements, revenue, ROI) · Analyze market data for sales strategies; define product objectives for marketing communications · Collaborate with engineering/production/marketing/sales through dev, QA, release; balance resources · Develop positioning and messaging.
Requirements: Strong PM experience · Full lifecycle success · Cross-functional team management · Finely tuned product marketing strategies · Exceptional writing/editing, presentation, public speaking.
"""

""" TESTCASE #2 STRONG MISMATCH
user_skills = "prioritization, roadmapping, data literacy and analytics, UX/UI design principles, product development lifecycle management, strategic thinking, user empathy, communication, AI literacy, forecasting, emotional intelligence and leadership"
job_description = "Chef Responsibilities: food quality and timeliness · menu planning (budget, seasonal ingredients) · oversee kitchen operations · coordinate and assist kitchen staff · train staff on menu items · stocktaking and reordering · enforce safety/sanitation · create new recipes · follow industry trends · act on feedback.
Chef Requirements: culinary school degree/diploma · past chef experience · advanced culinary knowledge · perfectionism in sanitation/quality · portfolio of creative dishes · expert multitasking · great leadership and interpersonal skills · stocktaking/resupply ability · exemplary work ethic under pressure · passion for delighting people with food."""

"""TEST CASE # 3 Edge: Empty/Whitespace Input
user_skills = "           "
job_description = "Looking for an Associate Product Manager with SQL, A/B testing experience, data analysis, roadmap planning, and experience with product analytics tools like Amplitude or Mixpanel.

TEST CASE # 4 Edge: Gibberish (well-formed, meaningless)
user_skills = "roses are red and violets are blue"
job_description = "new found art

TEST CASE # 5 Easy Baseline #1 (tech, clear match)
user_skills = "Python basics, SQL, Excel, power bi, basic data visualization, stakeholder communication"
job_description = "Looking for an Associate Product Manager with SQL, A/B testing experience, data analysis, roadmap planning, and experience with product analytics tools like Amplitude or Mixpanel.

TEST CASE # 6 Easy Baseline #2 (non-tech — domain shift + invented-gaps test)
user_skills = "lesson planning, classroom management, curriculum design, parent communication, student assessment, patience and empathy"
job_description = "Seeking a primary school teacher with experience in lesson planning, classroom management, curriculum development, student progress assessment, and strong parent-teacher communication skills."""


if len(user_skills.strip()) <2 and len(job_description.strip())<2 :
    print("Too short an input for User skills and Job Description. To accurately assess the gap between your skills and a desired job, I need clear and specific information. ")
elif len(user_skills.strip()) <2 :
    print("Too short an input for User skills. To accurately assess the gap between your skills and a desired job, I need clear and specific skills details. ")
elif len(job_description.strip())<2 :
    print("Too short an input for Job Description. To accurately assess the gap between your skills and a desired job, I need clear and specific job description details. ")

else:
    prompt = f"""
    You are a career coach helping a student/professional assess their market readiness for a job.
    Be a rigorous, honest evaluator — not an encouraging one. Your job is accuracy, not reassurance.

    Here are the student's current skills:
    {user_skills}

    Here is the job they want:
    {job_description}

    STEP 1 — BUILD THE CHECKLIST:
    Carefully extract every distinct requirement, responsibility, and qualification from the job
    description as a checklist — including secondary ones that are easy to overlook (e.g., timelines,
    cross-team coordination, specific analyses). Display this checklist in a properly formatted table.

    STEP 2 — EVALUATE EACH CHECKLIST ITEM:
    Work through the checklist. Every item must appear in either MATCHING or MISSING below — never skip one.

    OVERALL FIT (show this first, as a single highlighted line):
    Give a one-line overall fit read. If the overwhelming majority of the core requirements fall into
    MISSING and the candidate's skills are in a fundamentally different domain from the job, state this
    plainly — e.g., "Overall: low fit — these appear to be largely different domains; this looks like a
    career change." Otherwise, give a brief honest fit summary (e.g., "Overall: strong fit with a few
    gaps" or "Overall: partial fit — solid foundation, some important gaps"). Do not force a mismatch
    verdict when there is genuine overlap; only flag a domain mismatch when the gap is overwhelming.

    Then respond in exactly these three sections:

    MATCHING SKILLS: requirements the candidate's skills genuinely cover.
    Tag each with an evidence-anchored tier:
    - Strong match = the candidate EXPLICITLY has this skill (named directly, or unambiguously demonstrated). Not merely "foundational" or "related."
    - Partial match = the candidate's skill SUPPORTS this requirement but is inferred, indirect, or doesn't fully cover it.
    - Weak match = only a tangential/loose connection.
    RULES: Do NOT rate a match Strong just because a skill is broadly relevant — Strong requires explicit evidence.
    A skill that only "supports" or "could help with" a requirement is Partial at most.
    When you are unsure whether a skill truly covers a requirement, choose the LOWER tier, or move it to MISSING.
    Do not credit a skill as covering a requirement just to be encouraging.
    Show the tier label clearly at the start of each item. Cite the checklist item it maps to.

    MISSING SKILLS: requirements the candidate's skills do NOT genuinely cover.
    Tag each as Critical / Important / Nice-to-have based on how central the gap is to the role.
    Critical = core requirement, likely a dealbreaker; Nice-to-have = minor.
    Include requirements that need specific experience the skills list doesn't evidence
    (e.g., "proven experience," specialized frameworks) even if related skills exist.
    Show the tier label clearly at the start of each item.

    LEARNING PRIORITIES: the top 3 things they should learn first, in order.
    Display Learning Order (1-3): 1 = learn immediately; 3 = later. Add a brief reason.

    Do not overstate a match to seem helpful. Give a realistic, honest picture, politely.

    If the skills or the job description above are incomprehensible or lack real content,
    do not produce the three sections. Instead, clearly state that you need clearer inputs.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    config=types.GenerateContentConfig(
        temperature=0.2
    )
    )

    print(response.text)