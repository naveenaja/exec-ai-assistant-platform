import { Briefcase } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface ExecutiveBriefCardProps {
  brief: string;
}

export function ExecutiveBriefCard({ brief }: ExecutiveBriefCardProps) {
  return (
    <Card className="border-indigo-100 bg-gradient-to-br from-indigo-50 via-white to-white">
      <CardHeader>
        <div className="flex items-center gap-2">
          <div className="rounded-lg bg-indigo-600 p-2">
            <Briefcase className="h-5 w-5 text-white" />
          </div>
          <CardTitle className="text-xl">Executive Brief</CardTitle>
        </div>
      </CardHeader>
      <CardContent>
        <p className="text-base leading-relaxed text-slate-700 md:text-lg">{brief}</p>
      </CardContent>
    </Card>
  );
}
