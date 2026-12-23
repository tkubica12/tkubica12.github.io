---
format_version: 1
title: "Tokens for Christmas and the future of software"
eyebrow: "AI, subscriptions and custom software"
subtitle: "I built my own version of chess.com. I think a subscription would have been cheaper. But for how much longer?"
slug: vanocni-tokeny-a-budoucnost-software
date: 2026-12-23
language: en
source_language: cs-CZ
source_slug: vanocni-tokeny-a-budoucnost-software
translation: machine
translated_from_hash: "d4e853c6ebe1dc66bd9ec9ce880c35ee9944eac5e05e438402b6b9654b866ea6"
translation_status: current
status: experimental
published: true
canonical_url: "/en/2026/vanocni-tokeny-a-budoucnost-software/"
agent_friendly:
  source: "source.md"
  caveman: "caveman.md"
design:
  theme: simple-neutral
  density: presentation
---

I’d like to give you the perspective of someone who, through work, more or less has access to thousands of dollars’ worth of tokens a month (there’s an asterisk, of course). I get to use them both to do my job and to develop my own skills and those of the customers I work with. It’s not the hundreds of thousands of dollars some people get, but it’s not the few tens of dollars a lot of people have to work with either.

I’m talking about enterprise pricing here, meaning what we actually pay for what we use, with no subsidy. I don’t mean a [consumer subscription](/en/2026/subskripce-ve-svete-ai/) where, say, you pay $200, use what would have cost you $5,000 at API list prices, and the company might well be losing money on you.

Now, if you were going to give me a year of chess.com for Christmas or spend the same money on tokens, which do you think I’d pick?

::: group id="tom-suite" title="What do I do with all those tokens?"

::: card number="01" title="TomSuite"

Over the last few months I’ve been working on a bunch of things I’ve tentatively dubbed TomSuite. With GitHub Copilot I wrote [TomLook](https://github.com/tkubica12/ai-outlook) (my own Outlook, mostly the calendar part), [Tomas Commander](https://github.com/tkubica12/TomasCommander) (a two-pane file manager), [an alternative to chess.com](https://github.com/tkubica12/tomchess), [Audio Switcher for Windows](https://github.com/tkubica12/audio-switcher) (a better way to handle input and output devices), [VoicePrompt](https://github.com/tkubica12/cot-voice-recorder) (voice recording that actually works, doesn’t rip me off with a subscription, is really good yet ridiculously simple and no, it will never get any more stupid features I don’t need), Knowledge Studio, [TomTeams](https://github.com/tkubica12/agent-demos/tree/main/autopilots-on-azure/chat-simulator) (a Teams chat simulator for testing agents) and so on.

Incidentally, try talking your favorite software vendor into throwing out three quarters of the features in their product and adding the ones you happen to need. One example. A lot of the meetings in your Outlook calendar are online, but some are at a customer’s office. For those you need to block out travel time! In TomLook I can do that with a right-click or when I create the meeting. I just pick how much time I want, say 30 minutes, and it blocks it out both before and after the meeting. Am I really the only one who wants this? Oh well, I’ve got it now, so I’m happy.

I’ve also got a great website and a whole system for our family sightseeing trips, where we’re somewhere different every day. I’ve worked on a personal Hermes agent for each member of the family, including some custom security measures, and built more demos for work than I can count (for example, [agent-demos](https://github.com/tkubica12/agent-demos), [GitHub Copilot Demo](https://github.com/tkubica12/gh-copilot-demo), [Copilot CLI in Azure Container Apps Sandboxes](https://github.com/tkubica12/aca-sandbox-copilot), [AI Workflow Orchestration](https://github.com/tkubica12/azure-ai-workflow-orchestration), the [GitHub Loop Engineering workshop](https://github.com/tkubica12/github-loop-engineering) and the [Foundry workshop](https://github.com/tkubica12/foundry-workshop)).

It’s shocking how little protection some personal bots have around email access and how they handle the human in the loop. I want my agent to find out if a Christmas present has made it to the parcel locker yet. Does it need the PIN to pick it up? And what good is read-only access to my email if the agent can read a password reset link? If someone gets it to divulge the link via prompt injection, I’ve got a problem with services that let you in with just an emailed code or a magic link instead of requiring a second factor. Have a look at my [agent-mail-guard](https://github.com/tkubica12/agent-mail-guard). It does a slightly better job of this. If I ask how much I owe for electricity, surely the agent shouldn’t have to ask me for permission to open the bill. It never gets the PDF in the first place. I extract the text in an isolated process with no network access, convert HTML emails to Markdown and give the agent just the text. You can hide all sorts of things in HTML and PDFs. And since a prompt injection can be right there in the text too, I also run [Horizon Labs Prompt Injection Guard Small](https://github.com/tkubica12/agent-mail-guard/blob/main/REFERENCE.md#horizon) locally to detect it.
:::

::: card number="02" title="If something interests me, I build a demo"

When I come across an interesting project, technology or product, my workflow isn’t to read up on it or find a slide deck. I build a complete demo so I can get my head around it.

Say I want to know the difference between Azure Logic Apps and the Durable Task SDK with Durable Task Scheduler. I could look up a comparison table. Or I could [implement the same order fulfillment process in both](https://github.com/tkubica12/azure-ai-workflow-orchestration).

These days I can follow up on every little idea I have. Absolutely anything goes. How about a calculator to run through some scenarios for self-hosted models? Different models, quantization levels, hardware configurations, test scenarios? What would have been a passing thought turns into research, calculations, tests and an interactive calculator.

How about building myself a harness arena? I haven’t made that one public yet, but take a look at [a different experiment of mine in agent-demos](https://github.com/tkubica12/agent-demos/tree/main/agent-harness-comparison). I took one research app and tried swapping out the harness underneath it (LangChain Deep Agents, Microsoft Agent Framework, GitHub Copilot SDK or Pi) to see how it behaved. How about digging into AI security and trying things like [OpenShell](https://github.com/ai-openshell/openshell), [Agent Sandbox on Kubernetes](https://github.com/kubernetes-sigs/agent-sandbox), [Agent Substrate](https://github.com/agent-substrate/substrate), [Agent Governance Toolkit](https://opensource.microsoft.com/blog/2026/04/02/introducing-the-agent-governance-toolkit-open-source-runtime-security-for-ai-agents/) and whatever else looks interesting? Or comparing decision models?

[OpenAI Skydive](https://openai.com/index/meet-skydive/) comes out (a new generation of human-computer interaction) and someone immediately builds an open source take on it called [Opensky](https://github.com/saadkamal/opensky). Interesting, but a couple of things about the project don’t quite work for me (the author isn’t experimenting with decision models or using MAI models for transcription). So do I wait for him to add those, or do we make a lightweight fork called [Tomputer](https://github.com/tkubica12/tomputer) and experiment with that? The latter, obviously.
:::

:::

::: group id="za-co-platim" title="So why would I still buy software?"

::: card number="03" title="How much does it cost me to lose a game of chess?"

Building my own chess.com is no big deal, but today it’s probably cheaper to buy it as SaaS than to spend my own tokens building the platform and then pay for an LLM to go over my games. Of course, I didn’t code up a few million people to play chess with me. And that’s another thing - **the network effect**. If I want a five-minute game right now against someone roughly my own strength, I’ll still go to the platform where those people are! That’s not what I wrote TomChess for. I want to play against the computer, have it explain what stupid thing I just did, go back to that position and try playing it differently. I’ll train on my own platform.

If another thousand people get my software, I can spread the development cost quite nicely across all of them. Trouble is, each of us will do something completely different and equally stupid in our game, and I have to explain it to each player individually. **I can’t spread the cost of those tokens across a thousand people.**

Do I even need an LLM to analyze my chess game? In TomChess, Stockfish calculates the lines, code checks what actually happened on the board and the LLM turns that into sentences I can understand.

The value used to be in being able to write the software. From what I’m seeing, that’s just not a problem anymore. For now there’s still value in writing it once and using it many times, optimizing it, finding economies of scale and figuring out a business model. And then there’s that network effect. The more of you play on the platform, the more I want to play there too.

That’s one thought. The very next one is **how long will that last?**
:::

::: card number="04" title="How long can you hang on to your head start?"

Look at the range of things the people at [ArtCraft](https://getartcraft.com/apps) have taken on. Photo editing, vector graphics, video editing, CAD, spreadsheets. And I meant “immediately” quite literally when I mentioned Opensky above. OpenAI announced Skydive on December 14. The release date on GitHub for [Opensky 0.3.0](https://github.com/saadkamal/opensky/releases/tag/v0.3.0)? December 14 (UTC). As of today, December 23, 2026, [Opensky](https://github.com/saadkamal/opensky) has 7,652 stars and [842 commits](https://github.com/saadkamal/opensky/commits/main/) on the main branch.

Copy your idea? No problem at all! I’m not saying you’ll have all of Photoshop by tomorrow (that’ll take three days - and yes, specialized cloud models that you have to train and that are too big to run on your computer anyway are hard to catch up with). But I don’t need all of Photoshop either. All I need by tomorrow is the handful of things I pay for it to do. **And the handful of things you pay for it to do might be entirely different.**
:::

::: card number="05" title="Would I pay a lawyer for a document AI wrote for me?"

The advantage that remains is consistent quality over time and trust. Editing photos is one thing. Having AI file your taxes is quite another. A mistake can cost you a fair bit of money, never mind contracts and major legal decisions.

I’m not saying AI can’t do it. Quite the opposite. I think **AI is already better than a cheap lawyer, and I see no reason why, a year from now, it shouldn’t be better at every aspect of drafting documents** (arguing a case in court is a different matter - as long as the judge is human, I’d give you better odds with an AI-assisted human lawyer).

Suppose I have ChatGPT draft a contract and give a law firm the same assignment. They use exactly the same model, review the contract and send me back the very same document, down to the last comma. Did I waste my money?

Not as far as I’m concerned. I want to know whether the firm stands behind that contract and what responsibility it takes for its work. I don’t want humans working on their own (that could turn out to be overpriced and give me worse results). I want AI-first lawyers. I’d pick them over OpenAI or Anthropic. I trust those companies’ AI, but I wouldn’t look to them for legal guarantees. For now. This is changing and a year from now it’ll probably be different.
:::

:::

::: group id="na-jedno-pouziti" title="Single-use software"

::: card number="06" title="Why should I have to use it more than once?"

I think the fact that a chess subscription works out cheaper for me is temporary. The cost of building software will keep coming down until it makes economic sense to build it just for myself.

But there’s more! I won’t even have to build it once, iron out the bugs and maintain it. Ad hoc software is already technically feasible. Soon it’ll be affordable too.

In fact, I’m already there with my work demos. If writing the app taught me how something works, I’ve had a return on my investment even if I never run it again.

Back to our family trip. Suppose it’s going to rain all day tomorrow. What can we shuffle around in our plans for the next three days to get the indoor stuff in tomorrow? We’re staying somewhere different every night, we’ve already got timed tickets for two places and I’d rather not drive an extra 300 kilometers. I want to see a map with those three days laid out next to it. If I drag the castle visit from the day after tomorrow to tomorrow, I want to see how much that changes our driving time, whether we’ll still make our time slots and whether the castle is even open tomorrow.

**Software that adapts itself to the situation**, writing code and [a UI just for me](/en/2026/3-cesty-k-genui/) - technically, that works just fine today. And very soon the economics will work too.
:::

::: card number="07" title="What if we just wrote a program for the video?"

What models like Astra can do today by writing code to generate video is fascinating. Have a look at [Silk](https://developers.openai.com/showcase/silk) and then [Strata](https://developers.openai.com/showcase/strata). The brief for Strata was to start inside a proton and finish with a flyover of a huge data center. Notice what the author actually asks GPT-6.3 Astra to do. Build me a photorealistic, interactive 3D world that runs in a browser **and then make a film out of it**.

In [Afterlight](https://developers.openai.com/showcase/afterlight), Astra simulates the flow of water in real time. Where the wave folds over on itself, it blends in two simulations it ran ahead of time. What if I don’t like the angle I’m watching it from? I move the camera. I’ve got the other side of the water too!

It looks like the winner here might not be a specialized model generating video through diffusion (whether in pixel space or latent space) after all. It might be a general-purpose model that simply writes the code for the video. Hyperrealistic 3D and all.

What about music? Take a look at the [glass armonica](https://developers.openai.com/showcase/glass-armonica). Here Astra even programmed a musical instrument. You can play it yourself, record a tune and play it back on a loop. If I want to change the bass line in the second verse and leave everything else alone, wouldn’t it be rather handy to have the whole composition, instruments and all, as a program? Why would I need a specialized model to generate audio by diffusion for that?
:::

::: card number="08" title="What if I’d rather walk around in that world than watch the film?"

Did I mention I’ve built a few 3D worlds and games too? I can’t publish the source code yet, but yes, that happened.

[Google DeepMind showed us with Genie 3](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/) last year that you can move around a generated world in real time. There’s something else that interests me about the programming approach. If I build a dam across that water, I want the water level to rise on one side and the mill on the other side to stop working. What if it never occurred to the game developer that I might want to build a dam there?

My bet? Within a year and a day we’ll see 3D worlds generated in real time, with the game itself being coded as we go, depending on what I happen to think of doing next. We’ll be able to generate games on the fly.

How about a game the family could play together this Christmas, set in the places we visited this year, with a plot based on what happened to us there? How many families in the world would buy that particular game?

One. And that’ll be enough.
:::

:::

::: closing
So, tokens for Christmas, please. Though for some things I’ll still take the subscription for now. The one thing I don’t want is to pay someone for doing things the old-fashioned way.

If a chef cooks my steak sous vide ahead of time and then throws it on the grill, is that cheating or a good way to get it done exactly the way I like it? And what if a robot does the same thing six months from now?

I think we’ll have to start distinguishing between **wanting a meal and wanting an experience**. If it’s a meal I’m after, I’m happy to let the robot cook. After all, when I want to know what I should have played in that game, I ask Stockfish. But would I cheer it on?
:::
