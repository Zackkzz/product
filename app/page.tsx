import type { Metadata } from "next";
import { VetsimEntrance } from "@/features/entrance/components/vetsim-entrance";

export const metadata: Metadata = {
  title: "VetSim — practise the consultation",
  description: "Practise veterinary consultations with fictional cases, owner conversations, staged findings and formative feedback.",
};

export default function Home() {
  return <VetsimEntrance />;
}
