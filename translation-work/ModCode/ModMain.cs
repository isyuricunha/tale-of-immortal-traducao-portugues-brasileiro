using System;
using System.Reflection;
using HarmonyLib;
using MelonLoader;
using UnityEngine;

[assembly: MelonInfo(typeof(MOD_YuPtBr.LocalizationMelon), "Tale of Immortal PT-BR", "1.0.0", "Yuri Cunha")]

namespace MOD_YuPtBr
{
    public sealed class LocalizationMelon : MelonMod
    {
        private readonly ModMain mod = new ModMain();

        public override void OnApplicationStart()
        {
            mod.Init();
        }
    }

    public class ModMain
    {
        private static HarmonyLib.Harmony harmony;

        public void Init()
        {
            if (harmony != null)
                return;
            MelonLogger.Msg("[PTBR] Registrando pontos de localização.");
            harmony = new HarmonyLib.Harmony("MOD_YuPtBr.ExtraText");
            Patch(typeof(ConfGuideBaseEx), "text", new[] { typeof(ConfGuideBaseItem) },
                  nameof(LocalizeGuide), false);
            Patch(typeof(GameTool), "LS", new[] { typeof(string) }, nameof(LocalizeKey), false);
            Patch(typeof(GameTool), "LS", new[] { typeof(string), typeof(int) },
                  nameof(LocalizeKeyWithBackground), false);
            Patch(typeof(ConfLocalTextEx), "text", new[] { typeof(ConfLocalTextItem) },
                  nameof(LocalizeEntry), false);
            Patch(typeof(UIStartGameTip), "UpdateUI", Type.EmptyTypes,
                  nameof(LocalizeUpdateNotes), false);
            Patch(typeof(UIDLCBook), "UpdateUI", Type.EmptyTypes, nameof(LocalizeDlcLabels), false);
            Patch(typeof(UIDLCMain), "UpdateUI", Type.EmptyTypes, nameof(LocalizeDlcLabels), false);
            foreach (var method in AccessTools.GetDeclaredMethods(typeof(UIDLCSkillInfo)))
                if (method.Name == "InitData")
                    PatchMethod(method, nameof(LocalizeDlcLabels), false);
            MelonLogger.Msg("[PTBR] Complemento de localização iniciado.");
        }

        private void Patch(Type type, string name, Type[] signature, string handler, bool prefix)
        {
            try
            {
                var method = AccessTools.DeclaredMethod(type, name, signature);
                if (method == null)
                {
                    Debug.LogWarning("[PTBR] Método indisponível: " + type.Name + "." + name);
                    return;
                }
                PatchMethod(method, handler, prefix);
            }
            catch (Exception error)
            {
                Debug.LogWarning("[PTBR] Falha no patch " + type.Name + "." + name + ": " + error.Message);
            }
        }

        private void PatchMethod(MethodInfo method, string handler, bool prefix)
        {
            try
            {
                var patch = new HarmonyMethod(typeof(ModMain), handler);
                if (prefix)
                    harmony.Patch(method, prefix: patch);
                else
                    harmony.Patch(method, postfix: patch);
            }
            catch (Exception error)
            {
                MelonLogger.Warning("[PTBR] Falha no patch " + method.Name + ": " + error.Message);
            }
        }

        public void Destroy()
        {
            if (harmony == null)
                return;
            harmony.UnpatchSelf();
            harmony = null;
        }

        private static void LocalizeGuide(ref string __result)
        {
            __result = ExtraText.Guide(__result);
        }

        private static void LocalizeUpdateNotes(UIStartGameTip __instance)
        {
            LocalizeLabels(__instance, ExtraText.Notes);
        }

        private static void LocalizeDlcLabels(UIBase __instance)
        {
            LocalizeLabels(__instance, ExtraText.Label);
        }

        private static void LocalizeLabels(Component __instance, Func<string, string> translate)
        {
            foreach (var label in __instance.GetComponentsInChildren<UnityEngine.UI.Text>(true))
            {
                string translated = translate(label.text);
                if (translated != label.text)
                    label.text = translated;
            }
            foreach (var label in __instance.GetComponentsInChildren<TMPro.TMP_Text>(true))
            {
                string translated = translate(label.text);
                if (translated != label.text)
                    label.text = translated;
            }
        }

        private static void LocalizeKey(string __0, ref string __result)
        {
            LocalizeKeyWithBackground(__0, 1, ref __result);
        }

        private static void LocalizeKeyWithBackground(string __0, int __1, ref string __result)
        {
            if (__0 != null && ExtraCatalog.DlcByKey.TryGetValue(__0, out var translated))
                __result = GameTool.TextToData(translated, __1);
            else if (__0 != null && __0.StartsWith("startGameTipDesc", StringComparison.Ordinal))
                __result = ExtraText.Notes(__result);
        }

        private static void LocalizeEntry(ConfLocalTextItem __0, ref string __result)
        {
            if (__0 != null)
                LocalizeKey(__0.key, ref __result);
        }
    }
}
