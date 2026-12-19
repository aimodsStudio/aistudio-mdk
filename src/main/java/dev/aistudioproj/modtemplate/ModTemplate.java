package dev.aistudioproj.modtemplate;

import com.mojang.logging.LogUtils;
import dev.aistudioproj.modtemplate.registry.ModBlocks;
import dev.aistudioproj.modtemplate.registry.ModCreativeTabs;
import dev.aistudioproj.modtemplate.registry.ModItems;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.server.ServerStartingEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.slf4j.Logger;

/**
 * Главный класс мода. Значение MODID должно совпадать с mod_id в gradle.properties.
 * Здесь только подключаются реестры и шины событий — никакой игровой логики.
 */
@Mod(ModTemplate.MODID)
public class ModTemplate {
    public static final String MODID = "modtemplate";
    public static final Logger LOGGER = LogUtils.getLogger();

    public ModTemplate(FMLJavaModLoadingContext context) {
        // Шина событий мода (регистрации, жизненный цикл, DataGen)
        IEventBus modEventBus = context.getModEventBus();

        // --- Реестры (порядок не важен) ---
        ModBlocks.register(modEventBus);
        ModItems.register(modEventBus);
        ModCreativeTabs.register(modEventBus);
        // Новый реестр (звуки, сущности, BlockEntity, меню...) — добавлять сюда:
        // ModSounds.register(modEventBus);

        // --- Слушатели шины мода ---
        modEventBus.addListener(this::commonSetup);

        // --- Шина событий Forge (игровые события: сервер, игрок, мир...) ---
        // Регистрирует методы этого класса с @SubscribeEvent (см. onServerStarting).
        MinecraftForge.EVENT_BUS.register(this);

        // --- Конфиг ---
        context.registerConfig(ModConfig.Type.COMMON, Config.SPEC);
    }

    private void commonSetup(final FMLCommonSetupEvent event) {
        LOGGER.info("[{}] Common setup", MODID);
    }

    @SubscribeEvent
    public void onServerStarting(ServerStartingEvent event) {
        LOGGER.info("[{}] Server starting", MODID);
    }

    /** События, которые нужны только на клиенте. */
    @Mod.EventBusSubscriber(modid = MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static class ClientModEvents {
        @SubscribeEvent
        public static void onClientSetup(FMLClientSetupEvent event) {
            LOGGER.info("[{}] Client setup", MODID);
        }
    }
}
