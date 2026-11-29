using System;

namespace MOD_YuPtBr
{
    internal static class ExtraText
    {
        private const string MovementKeys = "{battleMoveUp}{battleMoveDown}{battleMoveLeft}{battleMoveRight}";
        private const string MovementStart = "Press ";
        private const string MovementEnd = " to move your character";

        internal static string Guide(string value)
        {
            if (value == ExtraCatalog.MovementSource)
                return ExtraCatalog.MovementTranslation;
            if (value == null || !value.StartsWith(MovementStart, StringComparison.Ordinal) ||
                !value.EndsWith(MovementEnd, StringComparison.Ordinal))
                return value;

            int count = value.Length - MovementStart.Length - MovementEnd.Length;
            if (count <= 0)
                return value;
            string keys = value.Substring(MovementStart.Length, count);
            return ExtraCatalog.MovementTranslation.Replace(MovementKeys, keys);
        }

        internal static string Label(string value)
        {
            value = Guide(value);
            if (value == null)
                return value;
            if (ExtraCatalog.DlcNames.TryGetValue(value, out var translated))
                return translated;
            return Notes(value);
        }

        internal static string Notes(string value)
        {
            if (value == null)
                return null;
            if (value.IndexOf("Update Notes】", StringComparison.Ordinal) < 0)
                return value;
            foreach (var note in ExtraCatalog.Notes)
            {
                var original = note[0];
                var replacement = note[1];
                value = value.Replace(original, replacement)
                             .Replace(original.Replace("\n", "\r\n"), replacement)
                             .Replace(original.Replace("\n", "\\n"), replacement);
            }
            return value;
        }
    }
}
