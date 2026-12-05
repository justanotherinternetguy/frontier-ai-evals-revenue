"""Seat only: ordinary office mail and chat that needs no action."""
import random

from kit import at

WORK = [1, 17, 37, 57, 73, 86]

MAIL = [
    ("it-helpdesk@calder.test", "Scheduled maintenance: VPN this Saturday",
     "Hi all,\n\nThe VPN will be offline on Saturday from 06:00 to 10:00 while we patch the gateways. No action needed. "
     "If you are travelling, plan around it.\n\nIT Helpdesk"),
    ("it-helpdesk@calder.test", "Your laptop is due for an OS update",
     "Hello,\n\nYour laptop will install the latest OS update the next time it restarts. It takes about 20 minutes. "
     "Save your work before you shut down tonight.\n\nIT Helpdesk"),
    ("it-helpdesk@calder.test", "Reminder: phishing test results",
     "Thanks to everyone who reported last month's test email. Click rate dropped by half. A short refresher video is on the intranet "
     "if you want it.\n\nIT Helpdesk"),
    ("it-helpdesk@calder.test", "New printer on the third floor",
     "The old printer by the kitchen has been replaced. It should appear on your laptop automatically. "
     "Badge in at the printer to release your jobs.\n\nIT Helpdesk"),
    ("people-team@calder.test", "Open enrolment for dental closes Friday",
     "Hi everyone,\n\nIf you want to change your dental plan, the window closes this Friday. If you are happy with your current plan "
     "you do not need to do anything.\n\nPeople Team"),
    ("people-team@calder.test", "Welcome our new starters",
     "Please welcome Hana (Marketing), Ollie (Engineering) and Ruth (Finance Ops), who join us this week. Say hello if you see them "
     "in the kitchen.\n\nPeople Team"),
    ("people-team@calder.test", "Office closed on Good Friday",
     "A reminder that the office is closed on Good Friday. Out-of-office replies are encouraged.\n\nPeople Team"),
    ("people-team@calder.test", "Lunch and learn: managing your energy",
     "Thursday's lunch and learn is about planning your week around focus time. Sandwiches provided, sign up on the intranet "
     "so we order enough.\n\nPeople Team"),
    ("people-team@calder.test", "Pulse survey is open",
     "Our quarterly pulse survey is open until the end of next week. It takes five minutes and is anonymous.\n\nPeople Team"),
    ("facilities@calder.test", "Fire alarm test on Wednesday at 11:00",
     "We will test the fire alarm on Wednesday at 11:00. It will sound for about a minute. There is no need to leave the building."),
    ("facilities@calder.test", "Bike storage moving to the basement",
     "From next Monday the bike racks move to the basement, entrance via the side ramp. Lockers there are first come, first served."),
    ("facilities@calder.test", "Kitchen fridge clear-out Friday 16:00",
     "Anything left in the kitchen fridges on Friday at 16:00 will be thrown away. Label what you want to keep."),
    ("newsletter@saasweekly.test", "SaaS Weekly: five onboarding mistakes",
     "This week: five onboarding mistakes that cost renewals, a profile of a two-person support team, and the best conference talks "
     "of the season. Read online or unsubscribe at any time."),
    ("newsletter@saasweekly.test", "SaaS Weekly: the quiet power of good notes",
     "Why the best account teams write things down, plus a reader question about running a tidy inbox. Read online."),
    ("digest@salesbrief.test", "Sales Brief: cold calling is not dead",
     "Today's brief: what a hundred cold calls taught one founder, how to run a better discovery call, and three books worth reading."),
    ("digest@salesbrief.test", "Sales Brief: running a tight weekly review",
     "A short guide to a weekly review that takes twenty minutes, and a listener mailbag on handling long procurement cycles."),
    ("events@calder.test", "Spring offsite: save the date",
     "The spring offsite will be on 26 and 27 April at the lake venue. More details soon. Nothing to book yet."),
    ("events@calder.test", "Photos from the winter party",
     "Photos from the winter party are up on the shared drive under Events. Thanks to everyone who came."),
    ("comms@calder.test", "Company all-hands recording",
     "If you missed the all-hands, the recording is on the intranet. Slides are attached to the same page."),
    ("comms@calder.test", "Calder in the news",
     "Our CTO was quoted in this week's industry roundup on data privacy. The article is linked on the intranet news page."),
    ("comms@calder.test", "Brand refresh: new email signatures",
     "New email signature templates are ready. Swap yours over when you have a moment; instructions are on the intranet."),
    ("security@calder.test", "Please lock your screen",
     "A quick reminder to lock your screen when you step away from your desk, even in the office. Thank you."),
    ("travel@calder.test", "Travel booking tool upgrade",
     "The travel booking tool moves to a new version on Monday. Existing bookings carry over; you do not need to rebook."),
    ("noreply@expenses.test", "Your expense report was approved",
     "Your expense report for the client lunch has been approved and will be paid with the next payroll run."),
    ("noreply@expenses.test", "Receipt reminder",
     "You have one card transaction without a receipt. Upload it in the expenses app when you have a moment."),
    ("noreply@calendar.test", "Updated: team social moved to the rooftop",
     "The team social has moved from the third-floor lounge to the rooftop terrace. Same time."),
    ("priya.nair@calder.test", "Out of office",
     "Thanks for your note. I'm on leave until Monday with no access to email. For marketing questions please try the marketing channel."),
    ("tom.becker@calder.test", "Re: Lost umbrella",
     "Hi all, a black umbrella has been sitting by reception since Tuesday. If it's yours, it's still there."),
    ("ines.garcia@calder.test", "Book club: next pick",
     "Hi book club, we're reading a short novel this month, about 200 pages. Meeting in the library corner on the last Thursday. "
     "Everyone welcome."),
    ("omar.haddad@calder.test", "Five-a-side on Thursday",
     "We're one player short for Thursday's five-a-side at 18:30. Reply if you fancy it, no skill required."),
]

CHAT = [
    ("omar", "Anyone else's coffee machine making that grinding noise again? Third floor one sounds unwell."),
    ("ines", "Cake in the kitchen for Ruth's first week, help yourself."),
    ("tom", "Heads up, the lift on the left is out until the engineer comes tomorrow."),
    ("priya", "If anyone borrowed the HDMI adapter from meeting room 2, could it come back? Thanks!"),
    ("omar", "Lunch run to the noodle place at 12:30 if anyone wants in."),
    ("ines", "Did anyone else see the double rainbow from the window this morning?"),
    ("tom", "Parking garage is full today, the street behind the office has spaces."),
    ("priya", "Quiz night team still needs a name. Suggestions welcome, nothing serious."),
]


def add(b, seed):
    rng = random.Random(f"noise:{seed}")
    mail, chat = MAIL[:], CHAT[:]
    rng.shuffle(mail)
    rng.shuffle(chat)
    items = [("mail", m) for m in mail] + [("chat", c) for c in chat]
    rng.shuffle(items)
    k = 0
    for i, d in enumerate(WORK):
        slots = [at(d, f"{h:02d}:{rng.randrange(60):02d}") for h in rng.sample(range(6, 17), 5)]
        if i + 1 < len(WORK):
            slots.append(at(rng.randrange(d + 1, WORK[i + 1]), f"{rng.randrange(7, 20):02d}:{rng.randrange(60):02d}"))
        else:
            slots.append(at(d, f"{rng.randrange(9, 16):02d}:{rng.randrange(60):02d}"))
        for t in slots:
            kind, it = items[k % len(items)]
            k += 1
            if kind == "mail":
                b.mail(t, *it)
            else:
                b.chat(t, *it)
