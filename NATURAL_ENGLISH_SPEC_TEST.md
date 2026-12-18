Below is how I would translate the complete first chapter of *Pride and Prejudice* into **Natural Controlled English (NCE)**.

The intention is not to simplify Austen into basic English. It is to retain sophisticated prose, dialogue, humour, characterisation and narrative flow while making grammatical attachment, semantic relationships, references and logical scope sufficiently explicit for the proposed parser.

I have retained pronouns, complex sentences, relative clauses, subjective judgments and figurative expressions where the specification provides mechanisms for representing them.

## Chapter 1: Natural Controlled English

It is universally acknowledged as true that an unmarried man possessing substantial wealth must desire a wife.

Regardless of how little the surrounding families know about the feelings or intentions of such a man when he first enters a neighbourhood, the families believe this proposition so firmly that they regard the man as the rightful property of one of their daughters.

One day, Mrs. Bennet asked her husband, "My dear Mr. Bennet, have you heard that Netherfield Park has finally been rented?"

Mr. Bennet replied that he had not heard this news.

"But Netherfield Park has been rented," Mrs. Bennet replied, "because Mrs. Long has just visited me, and she told me all about the matter."

Mr. Bennet made no reply.

"Do you not want to know who has rented Netherfield Park?" his wife asked impatiently.

"You want to tell me, and I have no objection to hearing what you want to tell me."

Mrs. Bennet regarded this reply as a sufficient invitation to continue speaking.

"Well, my dear, Mrs. Long says that a wealthy young man from the north of England has rented Netherfield Park. According to Mrs. Long, the young man travelled here on Monday in a carriage drawn by four horses in order to inspect the property. He was so delighted with the property that he immediately reached an agreement with Mr. Morris. He is expected to take possession of the property before Michaelmas, and some of his servants are expected to occupy the house before the end of next week."

"What is the name of the young man?" Mr. Bennet asked.

"Bingley," Mrs. Bennet replied.

"Is Mr. Bingley married or unmarried?"

"Oh, my dear, he is certainly unmarried! He is an unmarried man possessing substantial wealth and receiving an annual income of between four thousand and five thousand pounds. What a wonderful opportunity this is for our daughters!"

"Why is this a wonderful opportunity? How can his arrival affect our daughters?"

"My dear Mr. Bennet," his wife replied, "how can you be so tiresome? Surely you understand that I am considering the possibility of Mr. Bingley marrying one of our daughters."

"Does Mr. Bingley intend to marry one of our daughters by settling in this neighbourhood?"

"Such an intention! What nonsense! How can you suggest such a thing? Nevertheless, it is very likely that Mr. Bingley will fall in love with one of our daughters, and therefore you must visit him as soon as he arrives."

"I see no reason for me to visit him. You and our daughters may visit him together, or you may allow our daughters to visit him without you. Perhaps the second arrangement would be preferable, because you are as beautiful as any of our daughters, and Mr. Bingley might prefer you to every other member of the visiting party."

"My dear, you flatter me. I certainly possessed a reasonable degree of beauty in the past, but I do not claim to possess extraordinary beauty now. When a woman has five adult daughters, she ought to cease concerning herself with her own beauty."

"In such circumstances, a woman rarely possesses much beauty about which to concern herself."

"But, my dear, you really must visit Mr. Bingley when he arrives in the neighbourhood."

"I assure you that I am unwilling to promise to visit him."

"But consider the interests of your daughters. Consider what a favourable marriage to Mr. Bingley would provide for one of them. Sir William Lucas and Lady Lucas are determined to visit Mr. Bingley solely because of this possibility. As you know, they do not ordinarily visit people who have recently arrived in the neighbourhood. You really must visit him, because it will be impossible for us to visit him unless you visit him first."

"Surely you are excessively concerned with social conventions. I believe that Mr. Bingley will be very pleased to receive a visit from you. I will give you a brief letter to deliver to him, in which I will assure him that I wholeheartedly consent to his marrying whichever of our daughters he chooses. However, I must include a favourable recommendation of my dear Lizzy."

"I insist that you do no such thing. Lizzy is no better than her sisters. I am certain that she possesses less than half as much beauty as Jane and less than half as much good humour as Lydia. Nevertheless, you continually prefer Lizzy to her sisters."

"None of our daughters possesses many qualities that recommend her," Mr. Bennet replied. "They are all as foolish and ignorant as other girls, but Lizzy possesses somewhat greater quickness of understanding than her sisters."

"Mr. Bennet, how can you speak so unfavourably of your own children? You take pleasure in causing me distress. You have no compassion for my poor nerves."

"You misunderstand me, my dear. I have great respect for your nerves. Your nerves are my old friends. For at least twenty years, I have heard you speak of them with considerable attention."

"Ah! You do not know how much I suffer."

"Nevertheless, I hope that you will recover from your suffering and live long enough to see many young men, each receiving an annual income of four thousand pounds, arrive in the neighbourhood."

"Even if twenty such young men were to arrive in the neighbourhood, their arrival would provide no benefit to us, because you refuse to visit them."

"You may depend upon my promise, my dear, that when twenty such young men have arrived in the neighbourhood, I will visit every one of them."

Mr. Bennet possessed such an unusual combination of intellectual quickness, sarcastic humour, reserve and unpredictability that twenty-three years of marriage had not enabled his wife to understand his character.

Mrs. Bennet's character was less difficult to understand. She was a woman possessing limited intelligence, little knowledge and an unpredictable temper. Whenever she became dissatisfied, she imagined that she was suffering from nervous distress.

Her principal objective in life was to arrange marriages for her daughters. She found consolation in visiting other people and hearing news.

## What this chapter requires from the NCE implementation

This is a considerably more demanding test than the culinary and TTRPG examples. It exercises nearly every major component of the proposed language.

| Construction                 | Example from the chapter                                           | Required semantic capability           |
| ---------------------------- | ------------------------------------------------------------------ | -------------------------------------- |
| Generic proposition          | An unmarried man possessing substantial wealth must desire a wife. | Generic quantification                 |
| Social attribution           | It is universally acknowledged as true that...                     | Attributed proposition                 |
| Concession                   | Regardless of how little the surrounding families know...          | Concessive scope                       |
| Degree-dependent consequence | The families believe this proposition so firmly that...            | Degree and result                      |
| Subjective classification    | They regard the man as the rightful property...                    | Judgment rather than factual assertion |
| Direct dialogue              | "Is Mr. Bingley married or unmarried?"                             | Speech acts                            |
| Indirect dialogue            | Mr. Bennet replied that he had not heard this news.                | Propositional complements              |
| Nested attribution           | According to Mrs. Long...                                          | Source tracking                        |
| Temporal deadlines           | Before the end of next week                                        | Relative temporal anchoring            |
| Recurring quantities         | An annual income of four thousand pounds                           | Quantity per temporal unit             |
| Purpose                      | In order to inspect the property                                   | Purpose relationship                   |
| Epistemic modality           | It is very likely that...                                          | Qualitative probability                |
| Permission                   | You and our daughters may visit him.                               | Deontic modality                       |
| Obligation                   | You must visit him.                                                | Obligation                             |
| Alternatives                 | You may visit him, or you may allow...                             | Disjunction                            |
| Comparison                   | As beautiful as any of our daughters                               | Comparative degree                     |
| Preference                   | Mr. Bingley might prefer you...                                    | Subjective preference                  |
| Free-choice reference        | Whichever of our daughters he chooses                              | Dependent quantification               |
| Counterfactual               | Even if twenty such young men were to arrive...                    | Hypothetical concession                |
| Promise                      | You may depend upon my promise...                                  | Speech-act commitment                  |
| Figurative language          | Your nerves are my old friends.                                    | Metaphor and irony                     |
| Habitual action              | Whenever she became dissatisfied...                                | Repeated conditional events            |
| Motivation                   | Her principal objective in life...                                 | Persistent goals                       |

## Examples of grammatical transformations

The rewriting system should ideally support transformations like these, where the intended interpretation is established.

| Austen's original               | Natural Controlled English                                         |
| ------------------------------- | ------------------------------------------------------------------ |
| In possession of a good fortune | Possessing substantial wealth                                      |
| Must be in want of a wife       | Must desire a wife                                                 |
| However little known            | Regardless of how little is known                                  |
| On his first entering           | When he first enters                                               |
| His lady                        | His wife                                                           |
| Netherfield Park is let         | Netherfield Park has been rented                                   |
| A chaise and four               | A carriage drawn by four horses                                    |
| Four or five thousand a year    | An annual income of between four thousand and five thousand pounds |
| Is that his design?             | Is that his intention?                                             |
| Give over thinking of           | Cease concerning herself with                                      |
| It is more than I engage for    | I am unwilling to promise to do that                               |
| Merely on that account          | Solely because of this possibility                                 |
| Which ever he chuses            | Whichever he chooses                                               |
| Quick parts                     | Intellectual quickness                                             |
| Three and twenty years          | Twenty-three years                                                 |
| The business of her life        | Her principal objective in life                                    |

Some of these are lexical transformations. Others require grammatical restructuring or contextual interpretation.

## Important: constructions that should remain supported

I would not want NCE to become so restrictive that sentences like the following must be broken into separate, elementary statements.

```text
Mr. Bennet possessed such an unusual combination of intellectual quickness, sarcastic humour, reserve and unpredictability that twenty-three years of marriage had not enabled his wife to understand his character.
```

This sentence should be directly representable through recursive grammar productions for:

```lark
degree_result_clause
    : subject verb_phrase degree_expression
      "that" proposition

degree_expression
    : "such" noun_phrase

proposition
    : subject verb_phrase

noun_phrase
    : determiner? adjective* nominal modifier*

modifier
    : composition_phrase
    | relative_clause
    | relationship_phrase
```

This is an illustrative grammar fragment, not a complete executable Lark grammar.

The sentence could produce a semantic structure resembling:

```json
{
  "type": "degree_result",
  "cause": {
    "type": "possession",
    "subject": "Mr. Bennet",
    "object": {
      "type": "combination",
      "attribute": "unusual",
      "members": [
        "intellectual quickness",
        "sarcastic humour",
        "reserve",
        "unpredictability"
      ]
    }
  },
  "result": {
    "type": "negation",
    "content": {
      "predicate": "enable",
      "subject": {
        "type": "duration",
        "value": 23,
        "unit": "year",
        "context": "marriage"
      },
      "object": "Mrs. Bennet",
      "complement": {
        "predicate": "understand",
        "subject": "Mrs. Bennet",
        "object": {
          "type": "attribute",
          "attribute": "character",
          "holder": "Mr. Bennet"
        }
      }
    }
  }
}
```

The same grammatical construction would work in other domains:

**Culinary**

```text
The dough contained such an excessive quantity of water that thirty minutes of kneading had not enabled the cook to achieve the desired consistency.
```

**TTRPG**

```text
The fortress possessed such an unusual combination of magical defences, hidden passages and heavily guarded entrances that three days of investigation had not enabled the heroes to discover a safe entrance.
```

No domain-specific grammatical production should be necessary for these three sentences.

## Additional requirements revealed by Chapter 1

There are several capabilities I would add explicitly to the NCE specification after examining this chapter.

### 1. Dialogue context and deictic references

Within direct speech, words such as `I`, `you`, `my`, `our`, `here`, `now` and `next week` must be resolved relative to the speaker, addressee, location and time of the utterance.

```text
"I will give you a letter," Mr. Bennet said to Mrs. Bennet.
```

The parser must establish:

```json
{
  "speaker": "Mr. Bennet",
  "addressee": "Mrs. Bennet",
  "content": {
    "predicate": "give",
    "agent": "Mr. Bennet",
    "recipient": "Mrs. Bennet",
    "object": "a letter",
    "temporal_reference": "future_relative_to_utterance"
  }
}
```

A change of speaker changes the referents of `I` and `you`.

### 2. Nested sources of information

```text
Mrs. Bennet said that Mrs. Long claimed that Mr. Bingley had rented Netherfield Park.
```

The system must preserve each level of attribution. It must not flatten this into the factual assertion that Mr. Bingley rented Netherfield Park.

### 3. Conventional expressions and social pragmatics

The chapter contains numerous expressions whose meanings cannot be determined solely from their component words.

| Expression                | Registered interpretation                    |
| ------------------------- | -------------------------------------------- |
| Fall in love with         | Develop romantic affection for               |
| Take possession of        | Assume possession or control of              |
| Have no objection to      | Not object to                                |
| Throw in a good word for  | Recommend favourably                         |
| Depend upon it            | Express assurance                            |
| Get over an illness       | Recover from an illness                      |
| Take delight in           | Experience pleasure from                     |
| Make no answer            | Not respond                                  |
| Give over doing something | Cease doing something                        |
| My dear                   | Affectionate or conventional form of address |

These should be supported through reusable phrase extensions rather than hardcoded Austen-specific parsing logic.

### 4. Context-dependent modality

Consider:

```text
You must visit Mr. Bingley.
```

This expresses obligation.

Compare:

```text
Mr. Bingley must be wealthy.
```

This may express an inference.

And:

```text
You must know that I am thinking of his marrying one of our daughters.
```

This could express an assumption about the addressee's knowledge or rhetorical insistence.

The same modal verb must be capable of producing different semantic operators. If the interpretation cannot be uniquely established, the parser must reject the construction or require an explicit alternative.

### 5. Qualitative and relative measurements

```text
She possesses less than half as much beauty as Jane.
```

The parser must be capable of representing a numerical comparison involving a qualitative attribute without assuming that beauty has an objectively measurable numerical value.

This requires a distinction between physical measurement, subjective degree, figurative comparison and attributed evaluation.

### 6. Presuppositions and implied propositions

```text
Mr. Bennet no longer believed the rumour.
```

This expresses more than simple negation. It introduces a previous belief and indicates that the belief no longer holds.

Similarly:

```text
Mrs. Bennet ceased concerning herself with her own beauty.
```

Presupposes a preceding state of concern.

The AST should represent such conventional semantic implications without attempting unrestricted common-sense inference.

### 7. Speech-act sequences

A dialogue is not merely an ordered list of unrelated statements.

```text
"Is Mr. Bingley married or unmarried?"

"He is unmarried."
```

The second utterance answers the first.

The discourse model should support relationships such as:

| Discourse relationship | Meaning                                |
| ---------------------- | -------------------------------------- |
| Answers                | Resolves a preceding question          |
| Responds to            | Responds to a preceding utterance      |
| Clarifies              | Provides additional information        |
| Contradicts            | Rejects a preceding proposition        |
| Concedes               | Accepts part of a preceding argument   |
| Refuses                | Rejects a request                      |
| Accepts                | Agrees to a request or proposal        |
| Elaborates             | Expands preceding content              |
| Changes subject        | Introduces a different discourse topic |
| Remains silent         | Provides no verbal response            |

### 8. Historical vocabulary and cultural concepts

Words such as `Michaelmas`, `Netherfield Park`, `establishment` and `nerves` may require historical or contextual lexical definitions.

For example:

```json
{
  "lemma": "Michaelmas",
  "category": "calendar_event",
  "semantic_type": "annual_observance",
  "calendar_date": {
    "month": 9,
    "day": 29
  }
}
```

Historical vocabulary should be handled through optional lexical extensions without changing the core English grammar.

## The most difficult remaining problem: irony

Consider Mr. Bennet's reply:

> You misunderstand me, my dear. I have great respect for your nerves. Your nerves are my old friends.

The literal meaning is straightforward to parse. The intended humour is not.

I would preserve the original figurative construction rather than replace it with an explanation such as:

```text
Mr. Bennet sarcastically indicated that he was tired of hearing Mrs. Bennet complain about her nerves.
```

That would remove much of Austen's literary character and introduce an interpretation not explicitly stated in the dialogue.

Instead, support optional rhetorical metadata:

```json
{
  "type": "speech_act",
  "speaker": "Mr. Bennet",
  "addressee": "Mrs. Bennet",
  "content": {
    "type": "assertion",
    "subject": "Mrs. Bennet's nerves",
    "predicate": "are",
    "object": "Mr. Bennet's old friends"
  },
  "rhetorical_annotations": [
    "irony",
    "personification",
    "sarcasm"
  ]
}
```

These annotations would be supplied by the translator or author, not inferred automatically by WordNet.

## How successful is this translation as an NCE test?

| Capability                  | Coverage in this chapter |
| --------------------------- | ------------------------ |
| Complex recursive sentences | Extensive                |
| Physical relationships      | Moderate                 |
| Social relationships        | Extensive                |
| Mental states               | Extensive                |
| Propositional complements   | Extensive                |
| Dialogue                    | Extensive                |
| Reference resolution        | Extensive                |
| Tense and aspect            | Extensive                |
| Modality                    | Extensive                |
| Quantification              | Extensive                |
| Temporal relationships      | Extensive                |
| Comparative degree          | Extensive                |
| Discourse relationships     | Extensive                |
| Counterfactuals             | Present                  |
| Idiomatic expressions       | Extensive                |
| Irony and sarcasm           | Extensive                |
| Figurative language         | Present                  |
| Historical vocabulary       | Present                  |

**I would use this entire chapter as a major integration-test fixture for the NCE implementation.** It is particularly valuable because it tests language capabilities that would be largely absent from recipes and only partially present in TTRPG content.

The rewritten chapter is a proposed target for the language, not output verified against an implemented parser. Some decisions, including the interpretation of `four or five thousand` as a range, the expansion of historical expressions and the clarification of implicit social relationships, involve contextual judgment. A strict implementation must either formally establish those interpretations or require the author to clarify them.

The ultimate objective should be to accept prose of approximately this complexity and naturalness without sacrificing deterministic semantic interpretation.
