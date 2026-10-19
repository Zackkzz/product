# Project Proposal

## Problem Statement - the challenge this project addresses is:

Veterinary students and early-career veterinarians need opportunities to practice clinical interviewing, diagnostic reasoning, differential diagnosis development, physical examination interpretation, and treatment planning. However, access to real animal patients is limited by factors such as case availability, time, supervision requirements, animal welfare considerations, and the unpredictability of real clinical environments.
Traditional case studies can help students learn clinical concepts, but they are often static and do not allow learners to actively question a patient owner, respond to changing information, make diagnostic decisions, or receive detailed feedback on their entire reasoning process.
The project therefore addresses the lack of accessible, interactive, and repeatable environments in which veterinary learners can safely practise the complete diagnostic process.

## Problem Statement - the challenge is significant because:

Clinical diagnosis is a core skill for veterinarians and depends not only on medical knowledge, but also on communication, information gathering, interpretation of clinical findings, development of differential diagnoses, and decision-making.
Students may understand veterinary diseases theoretically but still struggle to apply that knowledge during realistic consultations. Limited exposure to a wide variety of cases can also make it difficult for learners to practise uncommon conditions or repeat challenging scenarios.
Mistakes during real clinical encounters may also have consequences for animal welfare. A simulated learning environment would allow users to make mistakes, receive feedback, and repeat cases without creating risk for real animals.
As a result, providing more opportunities for realistic and structured practice could improve learners' confidence and clinical reasoning before they apply these skills in real veterinary settings.

## Proposed Solution - The ML / AI / LLM -powered solution we are proposing is:

I propose an AI-powered veterinary clinical simulation platform that allows users to practice diagnosing virtual animal patients through realistic and interactive clinical cases.
Users would first select a case from a library containing animals with different conditions, symptoms, ages, species, and levels of difficulty. Each case would contain a predefined clinical scenario and an AI-powered simulated patient interaction.
Because animals cannot directly describe their symptoms, the conversational AI could simulate the pet owner or caregiver, who provides information about the animal's behaviour, symptoms, medical history, diet, environment, and other relevant details in response to the user's questions.
Users could interact with the simulated owner through typed conversation and perform the clinical consultation step by step.
After gathering the history, users would submit their top three differential diagnoses together with the clinical evidence supporting each possibility.
The system would then provide relevant physical examination findings. Users could use this additional information to revise their differential diagnoses and explain how their clinical reasoning has changed.
The platform would also allow users to: write a short patient summary or clinical note. Request diagnostic tests, laboratory investigations, imaging, or other clinical procedures. Interpret the resulting findings. Submit a final diagnosis or management decision. Receive an AI-generated score, case summary, and personalized feedback.

## Proposed Solution - The solution will effectively address the problem described above by:

The system will provide learners with a safe, repeatable, and interactive environment in which they can practise the complete veterinary diagnostic process instead of only answering static multiple-choice questions. Large language models can make the simulated consultations more realistic by allowing users to ask questions naturally rather than selecting from predefined dialogue options. The AI can respond according to the information contained in each clinical case while maintaining the behavior and knowledge expected from the simulated pet owner. The AI-based assessment system could evaluate multiple parts of the learner's performance rather than only checking whether the final diagnosis is correct. For example, it could assess whether the user asked important questions, identified relevant evidence, selected appropriate differential diagnoses, ordered suitable investigations, and demonstrated logical clinical reasoning. This allows the platform to provide detailed feedback about how the learner reached their conclusion, helping users identify specific areas that need improvement.

## End Beneficiaries - The end beneficiary group(s) that we hope to support are:

The primary beneficiaries are veterinary students, particularly students who are developing their clinical reasoning and diagnostic skills before or during clinical placements. Other potential beneficiaries include: Recently graduated veterinarians seeking additional diagnostic practice. Veterinary interns and trainees. Veterinary educators who want additional teaching and assessment tools. Veterinary schools seeking scalable simulation-based learning resources. Indirectly, animal owners and animals, who may benefit from veterinarians entering clinical practice with stronger diagnostic reasoning and communication skills.

## Expected Outcomes - Short term: The quantifiable, tangible change we aim to see in the immediate term of 12-18 months is:

The course deliverable would be a functional proof-of-concept prototype demonstrating the core AI-powered veterinary simulation workflow.
The prototype could include a limited database of approximately 10–20 simulated veterinary cases covering several common conditions and more than one animal species. The MVP should demonstrate that users can: Select a clinical case, conduct an interactive consultation with an AI-simulated pet owner, submit three differential diagnoses with supporting evidence, receive physical examination findings, update their clinical reasoning, write a patient summary, request diagnostic investigations, and receive an automated score and feedback.

## Expected Outcomes - Long term: The quantifiable, tangible change we aim to see in the longer term of 24-36+ months is:

A longer-term ambition would be to develop the platform into a comprehensive veterinary clinical simulation system that could be used as a supplementary teaching resource within Australian veterinary education. Within 24–36+ months, the project could aim to:
• expand the case library to 100 or more clinically reviewed cases across different animal species and veterinary disciplines.
• support 500 or more veterinary students or trainees.
• demonstrate a measurable improvement in clinical reasoning performance among regular users.
• achieve at least 80% positive learner satisfaction regarding the usefulness and realism of the simulations.
• allow educators to monitor student performance and identify common areas of difficulty.
• introduce different case difficulty levels, including common, complex, and uncommon conditions.
• establish pilot partnerships with veterinary schools or training organisations.
A longer-term goal could also be to personalise case selection using machine learning. For example, if a learner consistently struggles with gastrointestinal cases or selecting appropriate diagnostic tests, the system could recommend additional cases targeting those weaknesses.
The platform would therefore move from simply providing simulations toward becoming an adaptive clinical learning environment that responds to each learner's performance.

## Why is the use of AI / ML / LLM needed for your project compared to alternative technology? For example, being able to scale to 10x end beneficiaries, reduce the cost of the program by $5 per use, improve accuracy by 60%, etc.

The MVP will use an LLM to simulate conversations with animal owners, interpret students’ freely worded questions and provide personalised feedback on clinical reasoning. Static quizzes and branching scenarios support structured practice, but require manually written response paths and offer limited feedback on unexpected answers.
A hybrid approach will combine LLM dialogue with fixed, veterinarian-approved case facts and progression rules. This could expand access to independent practice while reducing repetitive tutor feedback. Proposed pilot targets are a 30% reduction in tutor feedback time and a 10-percentage-point improvement in reasoning scores compared with static cases.

## Have you already selected one or more AI / ML / LLM model(s) for your project?

No

## Describe what you are looking for in an AI / ML / LLM model.

We require a text-based LLM that can understand veterinary terminology, maintain consistent multi-turn conversations, follow English and clinical units, and adapt explanations to students’ experience. It should use supplied evidence, acknowledge missing information, resist attempts to reveal answers prematurely and produce structured outputs for validation.

## Performance Evaluation: How will you measure and evaluate the success of your AI / ML / LLM solution's performance? How will you determine success or failure?

• Baseline: Compare MVP with static, veterinarian-authored cases and fixed feedback covering the same learning objectives, using equal practice time.
• Representative cases: Include common dog and cat presentations, emergencies, ambiguous histories, incomplete information and Australian-context scenarios. Test different breeds, ages, student language styles and attempts to bypass simulation rules. Additional species will require separate validation.
• Data split: For 50 expert-reviewed cases, allocate 30 to development, 10 to validation and 10 to a locked final test. Keep related cases and paraphrases in the same split. Final cases must not influence prompt tuning; their approved facts are supplied only during final simulation runs, with answer keys restricted to debriefing and evaluation.
• Quality and safety: Target at least 95% factual consistency with approved case records and at least 90% of feedback responses rated 4/5 or higher for correctness and educational usefulness by veterinary educators. Any critical unsafe output or premature answer-key disclosure blocks release.
• LLM-judge validation: Two veterinary educators independently score at least 50 validation transcripts and adjudicate disagreements. Compare any automated judge with their ratings; require weighted kappa ≥0.70 before using it for routine screening. Humans retain final safety decisions.

## Technical Risks and Mitigations: What are the 1-2 most significant potential risks or unexpected repercussions with regard to your project and AI / ML / LLM model? What mitigations will you have in place to address them? Risks could include but are not limited to data quality, model outputs, user uptake, etc.

1. Incorrect or inconsistent teaching content: The LLM could invent findings, give misleading feedback or reveal the diagnosis early. Mitigations include fixed case records, stage-controlled information release, approved-reference retrieval, output checks, adversarial testing and veterinary review. Unsupported responses will fall back to approved text or educator assistance.
2. Limited or biased case coverage: A small dataset may overrepresent common companion-animal conditions and give misleading impressions of general capability. Mitigations include a documented coverage matrix, independent veterinary review, subgroup evaluation, clear scope limits and controlled expansion before supporting additional species or settings.

## Responsible AI Practices: What practices will you put in place to ensure that your AI solution is developed responsibly? Consider applicable regulations in your users’ locations.

The MVP will be an educational simulation tool. Veterinary educators will approve content, review flagged outputs and retain responsibility for assessment decisions. AI feedback will be formative, with an accessible correction and appeal process. We will determine which privacy regime applies to the operating institution: the Privacy Act 1988 and Australian Privacy Principles where applicable, and relevant state or territory requirements. Most public universities are outside the federal Act’s coverage, so institutional obligations must be checked. We will complete a privacy impact assessment, minimise student information, use synthetic or carefully de-identified cases, obtain necessary permissions and consent, and publish clear collection and AI-use notices. Access controls, encryption, retention limits and incident procedures will protect records. Public availability of teaching material will not be treated as permission to reuse it.

Simple Diagram or Process Flow: Upload a simple systems diagram or process flow that visually represents your solution's technical components.

## User interaction: Please describe in further detail how users will interact with the outputs of your solution.

Students sign in, select a case and receive the presenting complaint. They question the simulated owner, request examinations or tests, and receive staged findings consistent with the approved case. Optional hints support learning without immediately revealing the diagnosis.
Students then submit ranked differential diagnoses, a preferred diagnosis and supporting reasoning. The debrief compares their approach with the expert rubric, explains missed evidence, discusses reasonable alternatives and links to approved references. Feedback remains provisional where uncertainty exists.
Students can review their transcript, retry cases, track progress and flag errors. Educators can review flagged responses and cohort learning patterns, correct feedback and withdraw problematic cases. The interface will clearly distinguish simulated findings, AI-generated feedback and educator-approved reference material.

## Potential Scale: How can your project and its impact grow beyond what you have proposed in this application? For example, how can it extend to other geographies, apply to other use cases, serve as a model for other efforts, or advance the field?

The MVP could grow from a small prototype into a shared training platform across Australian veterinary schools. Its case library could expand to livestock, equine medicine, wildlife and emergency care, supporting students, veterinary nurses and continuing professional development.
The underlying simulation framework could also support other clinical education projects. Sharing reusable case structures and evaluation methods could help others develop and assess AI-based learning tools.

## Technical Sustainability: How would you technically maintain this work beyond COMP3110?

Beyond COMP3110, we would seek a university supervisor or student team to maintain the platform, with a veterinary educator responsible for clinical content. Documentation would cover setup, architecture, case authoring, evaluation, deployment and handover.
Dependencies would be version-pinned, reviewed regularly and updated for security issues. Automated checks would test core workflows and model behaviour before releases. Versioned cases, prompts and model configurations would support rollback.
Hosting and LLM costs would be controlled through usage limits, token budgets, caching of approved content and spending alerts. Continued availability would depend on securing a maintenance owner and modest ongoing funding.

## Sector Buy-In: Which stakeholders, communities, and/or potential user groups have expressed interest in your proposed solution? If none to-date, how do you plan to generate demand?

We plan to approach veterinary students, clinical educators, university veterinary schools and teaching clinics to validate the need and recruit pilot participants.
Demand generation would begin with a short demonstration and interviews about gaps in existing clinical reasoning practice. A small educator-supported pilot would assess usability, learning value and willingness to continue using the platform. Feedback would guide development, while evidence of educational benefit and manageable educator workload would support discussions about broader adoption.

## Contribution to Open Source: Are you willing to contribute to open source software and/or open data that could enable complementary AI for good efforts?

Unsure