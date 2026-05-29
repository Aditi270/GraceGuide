import type { Metadata } from "next";
import ChatApp from "@/components/ChatApp";
import "./globals.css";

export const metadata: Metadata = {
  title: "GraceGuide | Christian AI Assistant",
  description: "Scripture-grounded Christian AI assistant with safety and denomination awareness",
};

export default function Home() {
  return <ChatApp />;
}
