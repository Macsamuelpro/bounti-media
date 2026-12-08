"""Batch 2026-12-04 (UGC16-25B + kitchen K1-K3). Lines are the REAL audio (Whisper), misheard words fixed against the scripts.
App moments are live recordings of the Bounti design prototype (ugc/live), matched to the line; specs are (recording, from_s, to_s)."""
from ugc_projects import SCREENS
P = {}
def L(at, until, spec, coin=None, **k): return dict(kind="screen", at=at, until=until, live=spec, layout="cutout", coin=coin, **k)
LOGO = lambda at: dict(kind="logo", at=at)
URL = lambda at, off=0.0: dict(kind="url", at=at, off=off)
BROWSE = [("browse_feed", 0.5, 8.7)]
REQS = [("missions_detail", 11.64, 17.2)]                     # featured mission sheet: how it works, reward, pending then withdrawable
STEPS = [("find_claim", 4.6, 7.6)]                           # like bounty: step-by-step instructions sheet
VERIFY = [("find_claim", 7.4, 12.6)]                         # checking your settings, checking your like (no reward, no wallet change)
CLAIM = [("find_claim", 4.6, 9.0), ("find_claim", 12.9, 15.6)]
PARTNER = [("partner_create", 0.5, 1.38), ("partner_create", 3.05, 13.5)]   # loading gap 1.4-3.0 cut
def proj(title, pieces, inserts, sfx=(), lead0=0.0, **k):
    return dict(title=title, style="minimal", anim="fade", music="none", lead0=lead0, hook=dict(kind="none"), pieces=pieces, inserts=inserts, sfx=list(sfx), **k)
P["UGC16"] = proj("Myth-Busting", [
  ("c1", 0, "Let's clear something up."), ("c1", 1, "You don't have to be a social media influencer"), ("c1", 2, "to participate in brand opportunities."),
  ("c2", 0, "I think a lot of people associate working with brands"), ("c2", 1, "with having thousands of followers or building a huge online audience."),
  ("c3", 0, "But that's not the only way businesses can work with people."), ("c3", 1, "Take Bounti, for example."),
  ("c4", 0, "It's a platform where businesses post specific tasks,"), ("c4", 1, "and everyday people can join as hunters and complete those tasks in exchange for rewards."),
  ("c5", 0, "You don't need to be a celebrity or a content creator to explore the available bounties."), ("c5", 1, "You just need to find opportunities whose requirements you can meet."),
  ("c6", 0, "So if you've always thought brand opportunities weren't for you,"), ("c6", 1, "take a look at earnbounti.com.")],
  [LOGO("Take Bounti"), L("and everyday people", "You don't need", BROWSE), L("You just need", "So if you've", REQS), URL("take a look")],
  [("Let's clear", "whoosh-fast-medium"), ("Take Bounti", "pop-medium-in"), ("take a look", "notification-success-ding-ding")],
  clean=[("c5", 0.0, 3.2, (0.18, 0.74, 0.82, 0.86))])
P["UGC17"] = proj("Get Ready With Me", [
  ("c1", 0, "Get ready with me while I tell you about a platform I recently discovered."), ("c1", 1, "So, it's called Bounti."),
  ("c2", 0, "And basically, it's a platform that connects businesses looking for specific tasks to be completed"), ("c2", 1, "with people willing to do them."),
  ("c3", 0, "You join as a hunter,"), ("c3", 1, "explore the different bounties available"), ("c3", 2, "and find something that interests you."),
  ("c4", 0, "I was checking out some of the opportunities, and what's interesting is that each bounty has its own requirements and reward."),
  ("c5", 0, "So you can actually look through everything before deciding what you want to participate in."), ("c5", 1, "I think it's a pretty interesting way to discover opportunities online."),
  ("c6", 0, "Anyway, I'm off."), ("c6", 1, "But you should definitely check out earnbounti.com.")],
  [L("So, it's called", "And basically", [("browse_feed", 0.5, 5.0)]), L("I was checking", "So you can actually", REQS), URL("But you should")],
  [("So, it's called", "pop-medium-in"), ("Anyway, I'm off", "whoosh-fast-soft"), ("But you should", "notification-success-ding-ding")])
P["UGC18"] = proj("Mini-Documentary", [
  ("c1", 0, "Every single day, businesses need people to do things for them."), ("c1", 1, "But how do they find those people?"), ("c1", 2, "Think about it."),
  ("c2", 0, "A brand might need people to engage with its content,"), ("c2", 1, "visit its website,"), ("c2", 2, "try an app,"), ("c2", 3, "sign up for a service or complete a specific activity."),
  ("c3", 0, "And there are millions of people online who could participate in these activities,"), ("c3", 1, "but connecting the two isn't always straightforward.", (4.13, 6.36)), ("c3", 1, "That's where Bounti comes in.", (6.42, 7.57)),
  ("c4", 0, "Bounti creates a marketplace where businesses can post these opportunities,"), ("c4", 1, "and people can discover them, participate and earn rewards for completing the required tasks."),
  ("c5", 0, "It's a different way of connecting businesses with people."), ("c5", 1, "And that's the idea behind Bounti, a marketplace built around opportunities and participation. Explore it at earnbounti.com.")],
  [URL("And that's the idea", 4.2)],
  [("But how do", "bass-808-short"), ("Think about it", "bass-808-short")])
P["UGC19"] = proj("Before vs After", [
  ("c1", 0, "Here's the difference between how I used to spend my time online"), ("c1", 1, "and how I can use that time to explore opportunities now."),
  ("c2", 0, "Before, it was just the usual routine."), ("c2", 1, "Open my phone, scroll through social media, watch videos, like a few posts and repeat."),
  ("c3", 0, "But then I discovered Bounti."), ("c3", 1, "Now, alongside everything else I do online, I can explore different tasks that businesses and brands need people to complete."),
  ("c4", 0, "I can browse available bounties, check their requirements,"), ("c4", 1, "choose the ones that interest me and participate."), ("c4", 2, "It's a completely different way to look at opportunities online."),
  ("c5", 0, "Maybe your next scroll should take you somewhere more interesting."), ("c5", 1, "Discover Bounti at earnbounti.com.")],
  [LOGO("But then I discovered"), L("I can browse", "It's a completely", [("browse_feed", 0.8, 4.6), ("missions_detail", 11.64, 16.04)]), URL("Discover Bounti")],
  [("But then I discovered", "whoosh-fast-medium"), ("Discover Bounti", "notification-success-ding-ding")])
P["UGC20"] = proj("Unfiltered Review", [
  ("c1", 0, "I've been checking out Bounti, and if you're thinking about joining, here's what you should know."),
  ("c2", 0, "First, Bounti is not one of those platforms where you just sign up and automatically start earning."), ("c2", 1, "It's a bounty marketplace."),
  ("c3", 0, "Businesses and brands post specific tasks,"), ("c3", 1, "and hunters can browse those opportunities"), ("c3", 2, "and choose what they want to complete."),
  ("c4", 0, "Second."), ("c4", 1, "Every bounty has its own requirements and reward,"), ("c4", 2, "so you should always read the instructions before participating."),
  ("c5", 0, "And third."), ("c5", 1, "Completing a task doesn't necessarily mean instant approval."), ("c5", 2, "Your submission has to go through the platform's verification process."),
  ("c6", 0, "So it's important to understand what you're signing up for."), ("c6", 1, "That's Bounti in a nutshell. If you're interested, head over to earnbounti.com and explore it yourself.")],
  [L("It's a bounty marketplace", "Second.", BROWSE), L("so you should always", "And third.", STEPS), L("Your submission", "So it's important", VERIFY), URL("That's Bounti in", 1.7)],
  [("First, Bounti", "pop-small-in"), ("Second.", "pop-small-in"), ("And third.", "pop-small-in"), ("Your submission", "time-clock"), ("That's Bounti in", "notification-success-ding-ding")])
P["UGC21"] = proj("Opportunity Breakdown", [
  ("c1", 0, "I found three different types of opportunities you can explore on Bounti."), ("c1", 1, "Let me show you."),
  ("c2", 0, "First, you have engagement opportunities."), ("c2", 1, "These are tasks where businesses want people to interact with their social media content."),
  ("c3", 0, "Second, you have traffic opportunities."), ("c3", 1, "This is where businesses want people to visit their websites,"), ("c3", 2, "pages or other online destinations."),
  ("c4", 0, "And third, you have lead-generation opportunities."), ("c4", 1, "These involve tasks like signing up for a service or submitting information requested by a business."),
  ("c5", 0, "And these are just examples of the different kinds of activities"), ("c5", 1, "businesses can create bounties around."),
  ("c6", 0, "So there's more than one way to participate."), ("c6", 1, "Head over to earnbounti.com and explore what's available.")],
  [L("First, you have", "Second, you have", [("watch", 0.5, 7.0)]), L("Second, you have", "And third", [("m_visit", 0.6, 8.2)]), L("And third", "And these are", [("missions_detail", 11.64, 17.2)]), URL("Head over")],
  [("First, you have", "pop-small-in"), ("Second, you have", "pop-small-in"), ("And third", "pop-small-in"), ("Head over", "notification-success-ding-ding")])
P["UGC22"] = proj("Social-Media Economy", [
  ("c1", 0, "Think about this for a second."), ("c1", 1, "Millions of people create value for social media platforms without getting paid directly for their participation."),
  ("c2", 0, "We create content, watch videos, like posts, comment, share things and interact with brands,"), ("c2", 1, "and businesses spend money trying to get people to do exactly this thing."),
  ("c3", 0, "So what if there was a platform that created a direct connection between those businesses and the people willing to participate?"), ("c3", 1, "That's the idea behind Bounti."),
  ("c4", 0, "Businesses post bounties describing the actions they need,"), ("c4", 1, "and people join as hunters to discover and complete those opportunities in exchange for rewards."),
  ("c5", 0, "It's about making participation part of the opportunity. The internet has created so many opportunities. Bounti is building a way for people to participate in them. Visit earnbounti.com.")],
  [L("We create content", "and businesses spend", [("browse_feed", 0.6, 8.6)]), L("and businesses spend", "So what if", PARTNER), LOGO("That's the idea"),
   L("Businesses post bounties", "and people join", [("partner_create", 6.0, 13.4)]), L("and people join", "It's about", CLAIM), URL("It's about", 6.3)],
  [("That's the idea", "pop-medium-in"), ("It's about", "notification-success-ding-ding")])
P["UGC25B"] = proj("Hey, You're Broke", [
  ("c1", 1, "Hey, you're broke, right?"), ("c1", 2, "So why are you spending all day online giving away your time for free?"),
  ("c2", 0, "Think about it. You're constantly watching videos, liking posts, following accounts,"), ("c2", 1, "sharing content and interacting with brands."), ("c2", 2, "You're giving these platforms your attention every single day."),
  ("c3", 0, "But here's something you probably didn't know."), ("c3", 1, "There are businesses that actually need people to perform specific online activities."), ("c3", 2, "And that's where Bounti comes in."),
  ("c4", 0, "It's a platform where businesses post tasks, and you can join as a hunter, find opportunities, complete the required actions, and earn rewards when your submissions are approved."),
  ("c5", 0, "So instead of just scrolling endlessly,"), ("c5", 1, "why not explore opportunities that actually reward participation?"),
  ("c6", 0, "Anyway..."), ("c6", 1, "Don't just take my word for it."), ("c6", 2, "Go to earnbounti.com."), ("c6", 3, "Sign up and see what bounties are available.")],
  [L("Think about it", "You're giving", [("browse_feed", 0.5, 8.7)]), LOGO("And that's where"), L("It's a platform", "So instead", CLAIM), URL("Go to")],
  [("So why are you", "click-clap-firm"), ("Think about it", "bass-808-short"), ("And that's where", "pop-medium-in"), ("Go to", "notification-success-ding-ding")])
P["UGCK1"] = proj("Found Something Interesting", [
  ("c1", 0, "Okay, so I think I've finally found something interesting on the internet."),
  ("c2", 0, "You know how you're always on your phone,"), ("c2", 1, "scrolling, watching videos,"), ("c2", 2, "checking different apps?"),
  ("c3", 0, "Well, imagine actually getting rewarded for completing certain tasks for brands."), ("c3", 1, "That's what caught my attention."),
  ("c4", 0, "They're called bounties."), ("c4", 1, "You complete the task,"), ("c4", 2, "and there's a reward when your work is accepted and verified.")],
  [L("They're called", "MAIN", CLAIM)], [("They're called", "pop-small-in")])
P["UGCK2"] = proj("Always On Your Phone", [
  ("c1", 0, "It's actually funny how much time we spend on the internet."),
  ("c2", 0, "You wake up,"), ("c2", 1, "check your phone."), ("c2", 2, "You're eating, checking your phone."), ("c2", 3, "You're supposed to be sleeping,"),
  ("c3", 0, "and somehow..."), ("c3", 1, "you're still checking your phone."), ("c3", 2, "But most of the time..."), ("c3", 3, "you're just scrolling."),
  ("c4", 0, "That's why Bounti caught my attention."), ("c4", 1, "Discover tasks,"), ("c4", 2, "complete them and earn rewards.")],
  [LOGO("That's why Bounti"), L("Discover tasks", "MAIN", [("browse_feed", 0.8, 4.4), ("find_claim", 4.6, 7.6)])], [("That's why Bounti", "pop-medium-in")])
P["UGCK3"] = proj("Views vs Real Actions", [
  ("c1", 1, "Can we talk about something?"), ("c1", 2, "Businesses are spending money on advertising, but are they getting anything?"),
  ("c2", 0, "Like..."), ("c2", 1, "Congratulations,"), ("c2", 2, "your advert reached 100,000 people,"), ("c2", 3, "but how many actually downloaded your app?"),
  ("c3", 0, "How many signed up?"), ("c3", 1, "How many actually visited?"), ("c3", 2, "Because views and real actions are two different things."),
  ("c4", 0, "That's what I find interesting about Bounti."), ("c4", 1, "Businesses can pay for defined actions, not just exposure.")],
  [L("Businesses can pay", "MAIN", PARTNER)], [("That's what I find", "pop-medium-in")])
