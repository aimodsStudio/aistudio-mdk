package dev.aistudioproj.modtemplate.datagen;

import net.minecraft.data.PackOutput;
import net.minecraft.data.recipes.FinishedRecipe;
import net.minecraft.data.recipes.RecipeProvider;
import net.minecraftforge.common.crafting.conditions.IConditionBuilder;

import java.util.function.Consumer;

/** Генерирует рецепты (data/<modid>/recipes). */
public class ModRecipeProvider extends RecipeProvider implements IConditionBuilder {
    public ModRecipeProvider(PackOutput output) {
        super(output);
    }

    @Override
    protected void buildRecipes(Consumer<FinishedRecipe> writer) {
        // Пример: рецепт крафта (нужны импорты RecipeCategory, ShapedRecipeBuilder, Items)
        // ShapedRecipeBuilder.shaped(RecipeCategory.MISC, ModItems.EXAMPLE_ITEM.get())
        //         .pattern("###")
        //         .pattern("# #")
        //         .pattern("###")
        //         .define('#', Items.IRON_INGOT)
        //         .unlockedBy("has_iron_ingot", has(Items.IRON_INGOT))
        //         .save(writer);
        //
        // Пример: бесформенный рецепт
        // ShapelessRecipeBuilder.shapeless(RecipeCategory.MISC, ModItems.EXAMPLE_ITEM.get(), 2)
        //         .requires(Items.GOLD_INGOT)
        //         .unlockedBy("has_gold_ingot", has(Items.GOLD_INGOT))
        //         .save(writer);
    }
}
