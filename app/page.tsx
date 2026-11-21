import type { Metadata } from "next";
import { VetTutorEntrance } from "@/features/entrance/components/vettutor-entrance";

export const metadata: Metadata = {
  title: "VetTutor — practise the consultation",
  description: "Practise veterinary consultations with fictional cases, owner conversations, staged findings and formative feedback.",
};

export default function Home() {
  return <VetTutorEntrance />;
}
