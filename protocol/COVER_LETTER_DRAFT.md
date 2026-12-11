# Cover letter draft — Empirical Software Engineering

**To:** The Editors-in-Chief, *Empirical Software Engineering*  
**From:** Lei Wan, Department of Information Science, Nanchang University College of Science and Technology, Gongqingcheng, Jiujiang 332020, Jiangxi, China  
**Corresponding email:** 3946482335@qq.com  
**ORCID:** https://orcid.org/0009-0003-6151-1197  
**Subject:** Submission of “When Verifier Feedback Harms LLM-Based State Revision: Repair Suppression, Error Propagation, and Measurement Validity”

Dear Editors-in-Chief,

Please consider my manuscript, “When Verifier Feedback Harms LLM-Based State Revision: Repair Suppression, Error Propagation, and Measurement Validity,” for publication in *Empirical Software Engineering*. It investigates how verifier messages affect subsequent repair decisions, completed changes, and the measurement of those changes. The study uses 36 controlled code and structured-state tasks, 72 clean and buggy starting snapshots, and 3,408 scheduled and recorded Actor branches.

The held-out experiments show that a defect-absent diagnosis can sharply suppress necessary repairs for one Actor. Mixed-validity feedback can also induce invalid edits, while executor guards block some further proposals. An offline predicate-level audit found that a whole-task exception fallback overstated the number of damaged check groups without changing the number of branches with any damage. The manuscript reports both scoring tracks and a negative methodological result: a frozen plug-in benefit selector is algebraically equivalent to matched empirical selection and does not improve on simpler pooled alternatives in the held-out evaluation.

The complete replication package is publicly available at https://github.com/waildeshouxinxiang-design/VAC-Lab-Replication. The replication archive contains the frozen trajectories, task stimuli, both evaluator implementations, analysis scripts, figures, tables, and an offline reproduction command. A separate flat LaTeX archive contains the submission source. The paper states the limits of its controlled task suite and two API-served model families, and discloses the use of generative AI in research and manuscript preparation.

I confirm that this manuscript is original, has not been published or submitted elsewhere, and is not under consideration by another journal. I am its sole author, approve its submission, and accept responsibility for its contents and the accuracy of its declarations.

Thank you for considering the manuscript.

Sincerely,

Lei Wan  
Department of Information Science, Nanchang University College of Science and Technology, Gongqingcheng, Jiujiang 332020, Jiangxi, China  
3946482335@qq.com
