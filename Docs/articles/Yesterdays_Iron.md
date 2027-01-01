# The World Isn’t Running on AI. It’s Running on Yesterday’s Iron.

If you spend too much time on tech news feeds, you would assume the modern economy runs entirely on GPU clusters, agentic workflows, and serverless microservices. It is a seductive picture, right up until you look at what actually clears your paycheck, tracks hospital billing, or bends sheet metal on a factory floor.

Beneath the glossy layer of AI hype sits a massive, load-bearing bedrock of legacy technology. It is not glamorous, nobody demos it on a keynote stage, and most of it was supposed to be retired twenty years ago. It is still here for one simple reason: it works, and ripping it out is terrifying.

## Mainframes: The Trillion-Dollar Unfinished Rewrite

If you want to understand the gap between tech marketing and operational reality, start with the mainframe. Decades after the "death of the mainframe" was first declared, IBM Z hardware and COBOL remain deeply embedded in global banking, insurance, and government tax and benefit systems. You will still see the famous 2017 Reuters estimates cited everywhere, claiming that COBOL handles 95% of ATM swipes and 80% of in-person financial transactions. While those specific percentages have not been rigorously re-measured in years, the underlying reality has not changed. In 2025, the U.S. Government Accountability Office (GAO) reported that critical federal agencies still rely on COBOL and assembly language, including a Defense Department system built in 1964 that was originally slated for retirement in 2002.

Why have we not just rewritten it all in the cloud? Because decades of real-world edge cases are baked directly into that code, often with no documentation anywhere else. A nightly batch program that has reconciled exact decimal arithmetic for 30 years has survived production battles no test suite can replicate. That is why full from-scratch rewrites fail so often, and why the GAO found that out of 10 critical federal legacy systems flagged in 2019, only three modernizations were complete by early 2025. Today, the realistic play is not replacement; it is wrapping the mainframe in modern APIs and building reliable bridges around it.

## Minicomputers: The Quiet Workhorses That Never Left

Drop one tier down from the mainframe and you find the midrange "minicomputers," most famously the IBM AS/400 lineage, introduced in 1988 and now running as **IBM i** on Power Systems.

If you have ever watched a warehouse clerk, a regional bank teller, or a hospital administrator move rapidly across a black terminal with green text, you were likely looking at a 5250 screen tied to an IBM i system. Tens of thousands of companies across manufacturing, distribution, retail, and healthcare still run their core ERP and inventory on it. And it is not just coasting on inertia: IBM continues to ship updates, including IBM i 7.6 and Power 11 announcements in 2025. Because the database is built right into the OS and old programs compile to a hardware-independent layer, organizations can upgrade hardware without rewriting decades of RPG business logic. It is boring, reliable, and almost invisible to anyone who thinks enterprise software started with SaaS.

## DOS Boxes: Where Software Meets Steel

Step out of the air-conditioned server room and onto the factory floor, and the time machine goes even further back. Across global manufacturing, precision CNC machines, laser cutters, and diagnostic rigs are still tethered to air-gapped PCs running **MS-DOS, Windows 3.1, Windows 95, or Windows NT**.

This is not negligence. It is physics and economics. A heavy industrial stamping press or CNC lathe is built to last 30 to 40 years. The control software driving its proprietary interface card was written once, validated for millimeter-level tolerances, and never connected to the internet. Upgrading the controller does not mean clicking "Install Update." It means shutting down a profitable production line, rewriting control logic, and risking a half-million-dollar piece of iron. So plant engineers keep spare beige towers and floppy drives on standby, keep the boxes off the network, and do not dare touch them while they are cutting parts.

## Accidental Hybrid Cloud

For the last fifteen years, the industry narrative was a straight line: everything moves to the public cloud, and on-prem data centers go the way of the VHS tape.

Instead, the world stumbled into **hybrid cloud by accident**.

Very few CIOs drew up a grand blueprint saying, _"Let’s split our business across three decades of computing paradigms."_ It happened by accretion. You keep the mainframe and the IBM i box on-prem because they are too risky to move. You keep manufacturing controllers local because latency and hardware demand it. You build customer-facing web apps in the public cloud. Then you pull select AI and high-volume data workloads back to on-prem or colocation facilities to manage cost and security. By 2025, CoreSite’s _State of the Data Center_ report found that 98% of IT leaders had adopted or planned to adopt a hybrid IT model.

Hybrid cloud is not just a trendy architecture. It is the truce we signed with gravity.

---

For a long time, working on legacy systems was treated like a career dead end you were supposed to quietly outgrow. In 2027, I am not abandoning it for the sake of AI. The future I see is integration, and that means that I can't act like it doesn't exist or won't exist.

The organizations that actually win with AI will not be the ones waiting for a miracle rewrite that removes their mainframes, IBM i boxes, or factory-floor DOS machines. They will be the ones who know how to build practical, boring, reliable bridges between the systems running their business today and the AI tools shaping tomorrow.
