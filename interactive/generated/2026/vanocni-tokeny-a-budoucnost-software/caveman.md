# Vánoční tokeny a budoucnost software

META
- CZ 2026-12-23. `/2026/vanocni-tokeny-a-budoucnost-software/`, [zdroj](./source.md).
- Práce a rozvoj sebe i zákazníků: víceméně k dispozici tokeny řádově za tisíce USD měsíčně (s výhradami). Enterprise náklady na spotřebu, ne [consumer subskripce](/2026/subskripce-ve-svete-ai/). Ilustrace: 200 USD vs. 5 000 USD podle API ceníku, možná ztráta poskytovatele.
- Dárek: rok chess.com, nebo tokeny za stejné peníze?

## 01 TomSuite
- GitHub Copilot: [TomLook](https://github.com/tkubica12/ai-outlook) (blocker na přejezd před schůzkou i po ní, třeba 30 minut), [Tomas Commander](https://github.com/tkubica12/TomasCommander), [TomChess](https://github.com/tkubica12/tomchess), [Audio Switcher pro Windows](https://github.com/tkubica12/audio-switcher), [VoicePrompt](https://github.com/tkubica12/cot-voice-recorder), Knowledge Studio, [TomTeams](https://github.com/tkubica12/agent-demos/tree/main/autopilots-on-azure/chat-simulator) pro simulaci Teams chatu.
- Rodinné poznávací cesty, Hermes pro každého. Dema: [agent-demos](https://github.com/tkubica12/agent-demos), [Copilot](https://github.com/tkubica12/gh-copilot-demo), [Copilot CLI v ACA Sandboxes](https://github.com/tkubica12/aca-sandbox-copilot), AI Workflow Orchestration viz níže, [GitHub Loop Engineering](https://github.com/tkubica12/github-loop-engineering), [Foundry](https://github.com/tkubica12/foundry-workshop).
- Osobní boti: i read-only e-mail může odhalit PIN, kód či magic link. [agent-mail-guard](https://github.com/tkubica12/agent-mail-guard): HTML → Markdown, z PDF izolovaně offline vytáhnout text. I ten prověřit na prompt injection přes lokální [Horizon Labs Prompt Injection Guard Small](https://github.com/tkubica12/agent-mail-guard/blob/main/REFERENCE.md#horizon).

## 02 Pochopit = postavit demo
- [Logic Apps vs. Durable Task SDK + Scheduler](https://github.com/tkubica12/azure-ai-workflow-orchestration): stejná objednávka. Self-hosted modely: kvantizace, sestavy, testy, interaktivní kalkulačka.
- Harness aréna neveřejná. [Jiný pokus v agent-demos](https://github.com/tkubica12/agent-demos/tree/main/agent-harness-comparison): jedna research aplikace, Deep Agents, Microsoft Agent Framework, Copilot SDK, Pi.
- Bezpečnost: [OpenShell](https://github.com/ai-openshell/openshell), [Agent Sandbox](https://github.com/kubernetes-sigs/agent-sandbox), [Agent Substrate](https://github.com/agent-substrate/substrate), [Agent Governance Toolkit](https://opensource.microsoft.com/blog/2026/04/02/introducing-the-agent-governance-toolkit-open-source-runtime-security-for-ai-agents/).
- [Skydive](https://openai.com/index/meet-skydive/) → [Opensky](https://github.com/saadkamal/opensky) → [Tomputer](https://github.com/tkubica12/tomputer). Vlastní fork pro experimenty s decision modely a MAI přepisem.

## 03–05 Co ještě kupuju
- Šachy dnes asi levnější jako SaaS. Network effect: hrát s lidmi na platformě, trénovat ve svém. Vývoj rozpustím mezi tisíc hráčů, individuální vysvětlení ne. TomChess: Stockfish počítá, kód ověřuje, LLM vysvětluje. Zbývá optimalizace, opakované použití, výnosy z rozsahu.
- [ArtCraft](https://getartcraft.com/apps); Skydive oznámen a [Opensky 0.3.0 vydán](https://github.com/saadkamal/opensky/releases/tag/v0.3.0) 14. 12. 2026 UTC. K 23. 12. 2026: 7 652 hvězdiček, [842 commitů na main](https://github.com/saadkamal/opensky/commits/main/). Každý chce jinou část produktu. Specializované cloudové modely se dohánějí hůř.
- Fotky vs. daně a smlouvy: důvěra, kvalita, odpovědnost. Autor věří AI víc než levnému právníkovi, na dokumenty předpovídá další náskok do roka. I za stejnou smlouvu radši zaplatí AI-first kanceláři, která za ní stojí. U soudu člověk s AI.

## 06–08 Software na jedno použití
- S poklesem ceny se vyplatí aplikace pro jednoho i jednou. Demo zaplatí pochopení. Déšť na dovolené: [ad hoc UI](/2026/3-cesty-k-genui/) s mapou, třemi dny, jízdami, otevírací dobou a vstupenkami.
- [Silk](https://developers.openai.com/showcase/silk), [Strata](https://developers.openai.com/showcase/strata): GPT-6.3 Astra, interaktivní 3D → film. [Afterlight](https://developers.openai.com/showcase/afterlight): voda real-time + dvě předpočítané simulace. [Skleněná harmonika](https://developers.openai.com/showcase/glass-armonica): hratelný nástroj. Hypotéza: editovatelný program může porazit specializovanou difuzi obrazu i zvuku.
- Autor vytvořil několik 3D světů a her, zdrojáky neveřejné. [Genie 3](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/) už 2025: pohyb v generovaném světě. Tip do roka: hra doprogramuje i důsledky nové akce (hráz zastaví mlýn).
- Hra z rodinné cesty pro jedinou rodinu. Pod stromeček tokeny, na něco zatím i předplatné. Výsledek vs. zážitek: steak klidně od robota, nejlepší tah od Stockfishe, fandit chci člověku.
