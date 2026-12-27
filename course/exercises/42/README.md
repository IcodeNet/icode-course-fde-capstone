# Extraction on recorded replies

## Concept

Step 4.1 fixes what the extractor hands on, and reads any reply strictly. It has no reply to read yet. This step makes the call: one request to the Messages API per contract, with the contract's text and an instruction to answer with the terms as a JSON object. A real model's replies do not always do as asked, so the code around the call decides what to do with each kind of reply, and which ones a person must read.

## Theory

**The call.** `ask` sends the contract's text with a system prompt that names every key, asks for money as text and dates as YYYY-MM-DD, and says "Use null for anything the contract does not state. Never guess a value." The request is built exactly as in [course 2, Module 1](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/10/README.md); how to write a prompt is [Prompt engineering with local models](https://github.com/IcodeNet/icode-course-prompt-engineering)'s subject, not this course's.

**Reading a reply, in order.** This is [course 2, step 0.2](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/02/README.md) and [step 2.3](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/24/README.md), applied to contracts:

1. **The stop reason first.** A refusal or a reply cut off at the token limit goes to a person, with that reason, and is not repaired: a cut-off reply is missing what came next, and asking again with the same limit is likely to stop in the same place.
2. **Then the text.** The text of every text block, joined. It must be a JSON object as it stands. A reply with words around the JSON, or a list, is not one.
3. **One repair, at most.** The first time the text is not a JSON object, `ask_again` sends the same request, the reply, and "Your reply was not a JSON object. Answer with the JSON object only." If the second reply is not one either, a person reads the contract. There is never a third call: a loop of repairs costs money and hides a prompt that does not work.
4. **Then step 4.1's reading.** A JSON object is read by `read_terms`, so a value that does not fit is flagged, not sent to a person: one field to check rather than a whole contract.

**When the service fails.** An error status (an overloaded service answers 529) or a service that cannot be reached goes to a person with the reason. [Course 2, Module 5](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/50/README.md) teaches retries inside a deadline; the thin build keeps the SDK's retries off (`max_retries=0`) so each recorded reply is used once, and leaves retries for the next version.

**Recorded replies.** `recorded.json` holds invented replies in the exact shape the Messages API sends, with synthetic ids, and `recorded_client` plays them through httpx2's MockTransport, as [course 2, step 1.3](https://github.com/IcodeNet/icode-course-fde-models/blob/main/course/exercises/14/README.md) teaches. Nothing leaves your computer, there is no key and no charge. To see a real model read a contract for free, the end of this step shows how with Ollama; course 2's step 1.3 shows how to record a real reply.

## Check questions

```question
id: cut-off
prompt: A reply stops at the token limit halfway through the JSON. What does extract do?
options:
  - Sends one repair, because the JSON is broken
  - Sends the contract to a person with "the reply was cut off at the token limit", and makes no second call
answer: Sends the contract to a person with "the reply was cut off at the token limit", and makes no second call
explanation: >-
  The stop reason is read before the text. A repair asks the model to fix its answer; a cut-off reply is not an answer
  the model finished, and the same limit cuts it off again.
```

```question
id: one-repair
prompt: Why is there at most one repair?
options:
  - Because the SDK allows only two calls
  - Because each call costs money and time, and a model that fails twice on the same contract needs a person or a better prompt, not a third try
answer: Because each call costs money and time, and a model that fails twice on the same contract needs a person or a better prompt, not a third try
explanation: >-
  A bounded number of calls is also what makes the cost of a batch of contracts predictable, as course 2 Module 6
  shows.
```

```question
id: flag-or-person
prompt: The reply is a JSON object, and its season start is "1/6/27". Where does the contract go?
options:
  - To a person, because the reply is wrong
  - Into the results, with the season start flagged, because step 4.1 reads the reply and flags the one field that does not fit
answer: Into the results, with the season start flagged, because step 4.1 reads the reply and flags the one field that does not fit
explanation: >-
  Whole-contract reviews are for replies the code cannot read at all. A flagged field costs the contracts team one
  check in step 4.3's queue.
```

```question
id: why-recorded
prompt: In your own words, what do this step's tests prove, and what do they not?
answer: >-
  They prove that the code handles every kind of reply recorded here, clean, chatty, cut off, refused, overloaded or
  unreadable, the same way every time and at no cost. They do not prove that a real model reads acme-travel's
  contracts well: that is what the golden set measures. The replies here are invented, in the API's exact shape; on a
  real engagement, step 4.5's golden set runs on replies recorded from the real model.
explanation: >-
  Code and model are tested apart: the code by recorded replies, the model and prompt by the specification.
```

## Hands-on

`main.py` holds the prompt, `REPAIR`, a sample `CONTRACT`, step 4.1's reading as it is, the `Extraction` model, `recorded_client`, `ask` and `ask_again`. Write two functions, and read `test_main.py` first:

- `reply_text(message)`: the text of every text block of a reply, joined in order and stripped; other blocks are left out.
- `extract(client, case_id, text)`: one contract's terms, or the reason a person must read it, by the rules in the docstring, counting the calls made.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/42   # this step's folder: 42 is step 4.2
python main.py
```

It prints five outcomes: a clean reply in one call, a chatty reply repaired in two, a chatty reply twice for a person, a cut-off reply, and an overloaded service.

### Optional, free: a real model on your computer

Once the tests pass, you can watch a real model read the sample contract, at no cost. [Ollama](https://ollama.com/download) answers the Messages API on your own computer ([Ollama's Anthropic compatibility](https://docs.ollama.com/api/anthropic-compatibility)), so the same `extract` works with a client pointed at it. Run `npm run local-model` in the `course` folder first, then, in this step's folder:

```sh
python -c '
import anthropic, main
main.MODEL = "llama3.2"
client = anthropic.Anthropic(base_url="http://127.0.0.1:11434", api_key="ollama", max_retries=0)
print(main.extract(client, "acme-ct-01", main.CONTRACT))
'
```

The key is a placeholder that Ollama ignores, and nothing leaves your computer. A small local model often wraps its JSON in words or misreads a field, which is the point: every outcome is one `extract` already handles. No test needs this.

## Recap and next

One call per contract, the stop reason read first, one repair at most, and a person for everything the code cannot read, all tested on recorded replies. **Next:** step 4.3 adds the rules no reading can see, and the queue of rows the contracts team approves.
