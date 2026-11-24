import { Accordion } from "@antibody/ui/accordion/root";
import { AccordionContent } from "@antibody/ui/accordion/content";
import { AccordionItem } from "@antibody/ui/accordion/item";
import { AccordionTrigger } from "@antibody/ui/accordion/trigger";

import { QUESTIONS } from "@/app/(marketing)/lib/questions";

export function Faq() {
  return (
    <section className="mx-auto max-w-5xl px-4 py-16 md:px-8">
      <h2 className="text-xl font-semibold tracking-tight text-bone-bright">Questions</h2>
      <Accordion className="mt-8 max-w-3xl">
        {QUESTIONS.map((entry) => (
          <AccordionItem key={entry.id} value={entry.id}>
            <AccordionTrigger>{entry.question}</AccordionTrigger>
            <AccordionContent itemValue={entry.id} className="pb-4 text-bone">
              {entry.answer}
            </AccordionContent>
          </AccordionItem>
        ))}
      </Accordion>
    </section>
  );
}
