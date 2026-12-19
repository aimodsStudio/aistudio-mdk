package dev.aistudioproj.modtemplate;

import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.config.ModConfigEvent;

/**
 * Общий (COMMON) конфиг мода. Файл создаётся в run/config/{modid}-common.toml.
 *
 * Как добавить параметр:
 *  1. объявить ForgeConfigSpec.*Value через BUILDER (до вызова BUILDER.build());
 *  2. добавить публичное статическое поле;
 *  3. присвоить его в onLoad().
 */
@Mod.EventBusSubscriber(modid = ModTemplate.MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class Config {
    private static final ForgeConfigSpec.Builder BUILDER = new ForgeConfigSpec.Builder();

    // --- Параметры ---
    private static final ForgeConfigSpec.BooleanValue DEBUG_LOGGING = BUILDER
            .comment("Включить подробное логирование (для отладки)")
            .define("debugLogging", false);

    // Примеры других типов:
    // private static final ForgeConfigSpec.IntValue MAX_COUNT = BUILDER
    //         .comment("Максимальное количество")
    //         .defineInRange("maxCount", 16, 1, 64);

    static final ForgeConfigSpec SPEC = BUILDER.build();

    // --- Значения, доступные из остального кода ---
    public static boolean debugLogging;

    private Config() {
    }

    @SubscribeEvent
    static void onLoad(final ModConfigEvent event) {
        debugLogging = DEBUG_LOGGING.get();
    }
}
