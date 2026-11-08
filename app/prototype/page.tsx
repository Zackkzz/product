import { ConsultationPrototype } from "@/features/consultation/components/consultation-prototype";

export default function PrototypePage() {
  return <ConsultationPrototype showDiagnostics={process.env.NODE_ENV === "development"} />;
}
