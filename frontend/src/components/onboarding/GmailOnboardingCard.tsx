import Link from "next/link";
import { Mail, Sparkles } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export function GmailOnboardingCard() {
  return (
    <Card className="mx-auto max-w-2xl border-dashed border-indigo-200 bg-indigo-50/50">
      <CardHeader className="text-center">
        <div className="mx-auto mb-2 flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-600">
          <Mail className="h-7 w-7 text-white" />
        </div>
        <CardTitle>Connect Gmail to start AI analysis</CardTitle>
        <CardDescription>
          Link your Gmail account to unlock executive summaries, follow-up detection,
          opportunity intelligence, and relationship tracking.
        </CardDescription>
      </CardHeader>
      <CardContent className="flex justify-center pb-8">
        <Link href="/connect-gmail">
          <Button size="lg">
            <Sparkles className="h-4 w-4" />
            Connect Gmail
          </Button>
        </Link>
      </CardContent>
    </Card>
  );
}
