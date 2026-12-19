package dev.aistudioproj.modtemplate.datagen;

import dev.aistudioproj.modtemplate.ModTemplate;
import net.minecraft.data.DataGenerator;
import net.minecraft.data.PackOutput;
import net.minecraftforge.common.data.ExistingFileHelper;
import net.minecraftforge.data.event.GatherDataEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Точка входа DataGen. Срабатывает ТОЛЬКО при запуске Gradle-задачи runData.
 * Результат пишется в src/generated/resources (этот каталог коммитится в git).
 *
 * Чтобы подключить новый генератор: создать класс в этом пакете и добавить одну строку
 * generator.addProvider(...) ниже.
 */
@Mod.EventBusSubscriber(modid = ModTemplate.MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class DataGenerators {
    private DataGenerators() {
    }

    @SubscribeEvent
    public static void gatherData(GatherDataEvent event) {
        DataGenerator generator = event.getGenerator();
        PackOutput packOutput = generator.getPackOutput();
        ExistingFileHelper existingFileHelper = event.getExistingFileHelper();

        // --- Клиентские ресурсы (assets): модели и blockstates ---
        generator.addProvider(event.includeClient(), new ModBlockStateProvider(packOutput, existingFileHelper));
        generator.addProvider(event.includeClient(), new ModItemModelProvider(packOutput, existingFileHelper));

        // --- Серверные данные (data): рецепты и лут-таблицы ---
        generator.addProvider(event.includeServer(), new ModRecipeProvider(packOutput));
        generator.addProvider(event.includeServer(), ModLootTableProvider.create(packOutput));

        // Теги (блоков/предметов) потребуют event.getLookupProvider():
        // CompletableFuture<HolderLookup.Provider> lookupProvider = event.getLookupProvider();
        // generator.addProvider(event.includeServer(), new ModBlockTagProvider(packOutput, lookupProvider, existingFileHelper));
    }
}
